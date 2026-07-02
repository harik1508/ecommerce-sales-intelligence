import streamlit as st
from groq import Groq
import pymysql
import pandas as pd
import requests
import json
import os
from dotenv import load_dotenv

load_dotenv("C:\\ecommerce_project\\.env")

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# ── DB CONNECTION ──────────────────────────────────────────────
def get_db_connection():
    return pymysql.connect(
        host            = os.getenv("RDS_HOST"),
        user            = os.getenv("RDS_USER"),
        password        = os.getenv("RDS_PASSWORD"),
        database        = os.getenv("RDS_DB"),
        connect_timeout = 10
    )

def run_sql(query: str) -> str:
    try:
        conn = get_db_connection()
        df   = pd.read_sql(query, conn)
        conn.close()
        if df.empty:
            return "Query returned no results."
        return df.to_string(index=False, max_rows=20)
    except Exception as e:
        return f"SQL Error: {str(e)}"

def predict_churn(customer_data: dict) -> str:
    try:
        response = requests.post(
            "http://127.0.0.1:8000/predict",
            json=customer_data,
            timeout=5
        )
        result = response.json()
        return (
            f"Churn Probability: {result['churn_probability']*100:.1f}%\n"
            f"Prediction: {'Will Churn' if result['churn_prediction'] else 'Will Stay'}\n"
            f"Risk Tier: {result['risk_tier']}\n"
            f"Action: {result['recommended_action']}"
        )
    except Exception as e:
        return f"Churn API unavailable: {str(e)}"

def get_schema() -> str:
    return """
DATABASE SCHEMA (MySQL — ecommerce_db):

clean_orders: order_id, customer_id, order_status, order_purchase_timestamp,
              purchase_year, purchase_month, purchase_day, delivery_days, is_late

clean_customers: customer_id, customer_unique_id, customer_city, customer_state

clean_order_items: order_id, product_id, seller_id, price, freight_value, total_item_value

clean_order_payments: order_id, payment_type, payment_value, payment_installments

clean_order_reviews: order_id, review_score, review_comment_message

clean_products: product_id, product_category_name

clean_sellers: seller_id, seller_city, seller_state

clean_category_translation: product_category_name, product_category_name_english

KEY RELATIONSHIPS:
- clean_orders.customer_id → clean_customers.customer_id
- clean_order_items.order_id → clean_orders.order_id
- clean_order_payments.order_id → clean_orders.order_id
- clean_order_reviews.order_id → clean_orders.order_id
- clean_order_items.product_id → clean_products.product_id
- clean_products.product_category_name → clean_category_translation.product_category_name
"""

# ── TOOLS DEFINITION ───────────────────────────────────────────
tools = [
    {
        "type": "function",
        "function": {
            "name": "run_sql_query",
            "description": "Execute a MySQL SELECT query on the e-commerce database. Use this for ANY data question about revenue, orders, customers, products, delivery, reviews.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Valid MySQL SELECT query using clean_ table prefix"
                    }
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "predict_customer_churn",
            "description": "Predict churn risk for a customer profile using ML model.",
            "parameters": {
                "type": "object",
                "properties": {
                    "frequency":          {"type": "number",  "description": "Number of orders placed"},
                    "total_spent":        {"type": "number",  "description": "Total R$ spent"},
                    "avg_order_value":    {"type": "number",  "description": "Average order value R$"},
                    "avg_delivery_days":  {"type": "number",  "description": "Avg delivery days"},
                    "late_delivery_rate": {"type": "number",  "description": "Fraction of late deliveries 0-1"},
                    "avg_review_score":   {"type": "number",  "description": "Avg review score 1-5"},
                    "avg_installments":   {"type": "number",  "description": "Avg payment installments"},
                    "avg_freight":        {"type": "number",  "description": "Avg freight cost R$"},
                    "avg_item_price":     {"type": "number",  "description": "Avg item price R$"},
                    "freight_ratio":      {"type": "number",  "description": "Freight as ratio of item price"},
                    "credit_card_user":   {"type": "integer", "description": "1 if uses credit card"},
                    "peak_month":         {"type": "integer", "description": "Peak purchase month 1-12"},
                    "gave_bad_review":    {"type": "integer", "description": "1 if gave 1-2 star review"},
                    "gave_good_review":   {"type": "integer", "description": "1 if gave 4-5 star review"}
                },
                "required": [
                    "frequency","total_spent","avg_order_value","avg_delivery_days",
                    "late_delivery_rate","avg_review_score","avg_installments",
                    "avg_freight","avg_item_price","freight_ratio",
                    "credit_card_user","peak_month","gave_bad_review","gave_good_review"
                ]
            }
        }
    }
]

# ── AGENT LOGIC ────────────────────────────────────────────────
def run_agent(user_message: str) -> str:
    system_prompt = f"""You are an expert e-commerce data analyst assistant.
You have access to a real Brazilian e-commerce database with 100,000+ orders.
You also have a churn prediction ML model.

{get_schema()}

INSTRUCTIONS:
- ALWAYS use run_sql_query tool to get real data before answering any data question
- Write clean efficient MySQL queries using clean_ table prefix
- Present results clearly with business context
- Add insights and recommendations after showing numbers
- For churn prediction questions use predict_customer_churn tool
- Keep responses concise but insightful
"""

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user",   "content": user_message}
    ]

    max_iterations = 6
    for _ in range(max_iterations):
        response = client.chat.completions.create(
            model = "llama-3.1-8b-instant",
            messages    = messages,
            tools       = tools,
            tool_choice = "auto",
            max_tokens  = 2048
        )

        msg            = response.choices[0].message
        finish_reason  = response.choices[0].finish_reason

        # final answer — no tool call
        if finish_reason == "stop" or not msg.tool_calls:
            content = msg.content or ""
            # clean up any leftover raw function tags
            if "<function/" in content:
                content = "I ran your query but had trouble formatting the response. Please try again."
            return content

        # build assistant message with tool calls
        assistant_msg = {
            "role":       "assistant",
            "content":    msg.content or "",
            "tool_calls": []
        }

        tool_results = []

        for tc in msg.tool_calls:
            fn_name = tc.function.name
            try:
                fn_args = json.loads(tc.function.arguments)
            except Exception:
                fn_args = {}

            # execute tool
            if fn_name == "run_sql_query":
                result = run_sql(fn_args.get("query", ""))
            elif fn_name == "predict_customer_churn":
                result = predict_churn(fn_args)
            else:
                result = "Unknown tool"

            assistant_msg["tool_calls"].append({
                "id":       tc.id,
                "type":     "function",
                "function": {
                    "name":      fn_name,
                    "arguments": tc.function.arguments
                }
            })

            tool_results.append({
                "role":         "tool",
                "tool_call_id": tc.id,
                "content":      str(result)
            })

        messages.append(assistant_msg)
        messages.extend(tool_results)

    return "Agent reached maximum iterations — please try a simpler question."
# ── STREAMLIT UI ───────────────────────────────────────────────
st.set_page_config(
    page_title = "E-Commerce BI Agent",
    page_icon  = "📊",
    layout     = "wide"
)

st.markdown("""
    <h1 style='color:#1A56A0;'>📊 E-Commerce Sales Intelligence Agent</h1>
    <p style='color:#555;'>Powered by LLaMA 3.3 70B (Groq) + AWS RDS MySQL + XGBoost ML</p>
    <hr/>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("### 💡 Try These Questions")
    questions = [
        "What is the total revenue and number of orders?",
        "Which product category generates the most revenue?",
        "Show me monthly revenue trend for 2017",
        "Which states have the highest late delivery rate?",
        "What percentage of customers gave a 5-star review?",
        "Who are the top 5 sellers by revenue?",
        "What is the avg order value by payment type?",
        "Predict churn for a customer: 1 order, R$150 spent, 3-star review, 20-day delivery",
    ]
    for q in questions:
        if st.button(q, use_container_width=True):
            st.session_state["prefill"] = q

    st.markdown("---")
    st.markdown("**Database:** AWS RDS MySQL (Mumbai)")
    st.markdown("**AI Model:** LLaMA 3.3 70B via Groq")
    st.markdown("**ML Models:** XGBoost · Prophet · K-Means")
    st.markdown("**Dataset:** 100K+ Olist E-Commerce Orders")

# chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

prefill  = st.session_state.pop("prefill", "")
question = st.chat_input("Ask anything about your e-commerce data...")

if not question and prefill:
    question = prefill

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Querying your data..."):
            answer = run_agent(question)
        st.markdown(answer)

    st.session_state.messages.append({"role": "assistant", "content": answer})