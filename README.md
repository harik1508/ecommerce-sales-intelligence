# 🛒 E-Commerce Sales Intelligence Platform

An end-to-end data analytics and AI platform built on the 
[Olist Brazilian E-Commerce dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) 
(100,000+ orders). Covers the full data pipeline from raw CSV ingestion 
to an AI-powered business intelligence agent.

---

## 🏗️ Architecture

```
Raw CSVs (Kaggle)
      ↓
AWS S3 (Data Lake)
      ↓
Python ETL Pipeline (Pandas + SQLAlchemy)
      ↓
AWS RDS MySQL (Cloud Data Warehouse)
      ↓
┌─────────────────┬──────────────────┬─────────────────┐
│  Power BI       │  Tableau Public  │  ML Models      │
│  Dashboard      │  Dashboard       │  (3 models)     │
└─────────────────┴──────────────────┴─────────────────┘
      ↓
AI Business Intelligence Agent
(LLaMA 3.1 + Groq + Streamlit)
```

---

## 📁 Project Structure

```
ecommerce-sales-intelligence/
│
├── etl/
│   ├── extract/
│   │   ├── extract.py          # Extract from local CSVs
│   │   └── extract_s3.py       # Extract from AWS S3
│   ├── transform/
│   │   └── transform.py        # Clean & engineer features
│   ├── load/
│   │   ├── load.py             # Load to local MySQL
│   │   └── load_to_rds.py      # Load to AWS RDS
│   ├── logs/                   # Auto-generated pipeline logs
│   └── pipeline.py             # Master ETL runner
│
├── notebooks/
│   ├── eda_analysis.ipynb          # 7-chart EDA
│   ├── churn_prediction.ipynb      # XGBoost churn model
│   ├── sales_forecasting.ipynb     # Prophet forecasting
│   └── customer_segmentation.ipynb # K-Means clustering
│
├── api/
│   └── app.py              # FastAPI churn prediction endpoint
│
├── agent/
│   └── app.py              # Streamlit AI agent (LLaMA + Groq)
│
├── excel/                  # Power BI file + exported charts
├── .gitignore
├── requirements.txt
└── README.md
```

---

## 🚀 Phases Completed

### Phase 1 — SQL & Data Foundation
- Designed 8-table MySQL schema for e-commerce data
- Loaded 100K+ rows using Python + SQLAlchemy
- Wrote 20 analytical SQL queries (CTEs, window functions, JOINs)
- Built Excel report with pivot tables and charts

### Phase 2 — Python ETL Pipeline & EDA
- Modular ETL: `extract → transform → load` architecture
- Engineered features: delivery days, late flag, total item value
- 7-chart EDA notebook with business insights
- Automated logging for every pipeline run

### Phase 3 — AWS Cloud Deployment
- Raw data stored in **AWS S3** (ap-south-1 Mumbai region)
- ETL pipeline loads clean data to **AWS RDS MySQL**
- Configured VPC, Internet Gateway, IAM roles, security groups

### Phase 4 — BI Dashboards
- **Power BI** — 6 DAX measures, live RDS connection, 6 visuals
- **Tableau Public** — Published dashboard with shareable link

### Phase 5 — ML Models
| Model | Algorithm | Key Metric |
|---|---|---|
| Customer Churn Prediction | XGBoost | AUC = 0.967 |
| Revenue Forecasting | Prophet | MAPE = 21.2% |
| Customer Segmentation | K-Means (k=4) | 4 actionable segments |

- Churn model deployed as **FastAPI REST API**
- SHAP explainability for feature importance

### Phase 6 — AI Business Intelligence Agent
- Natural language → SQL → AWS RDS → Business insight
- Built with **LLaMA 3.1 8B** via Groq API + Streamlit UI
- Integrated with churn prediction ML API
- Sample questions answered automatically

---

## 🛠️ Tech Stack

| Category | Technologies |
|---|---|
| Languages | Python, SQL |
| Data Processing | Pandas, NumPy, SQLAlchemy |
| Cloud | AWS S3, AWS RDS, IAM, VPC |
| Databases | MySQL (local + AWS RDS) |
| BI Tools | Power BI, Tableau Public |
| ML Libraries | Scikit-learn, XGBoost, Prophet, SHAP |
| API | FastAPI, Uvicorn |
| AI Agent | LLaMA 3.1 8B, Groq API, Streamlit |
| Visualization | Matplotlib, Seaborn |

---

## 📊 Key Business Insights

- **R$16M+ total revenue** across 99K+ delivered orders
- **Health & Beauty** is the top revenue category at R$1.49M
- **São Paulo** accounts for ~40% of all revenue
- **7.87% late delivery rate** — directly correlates with low review scores
- **Dissatisfied Churners** segment: 14,802 customers with avg 1.75 stars
  and 22-day delivery — vs 9-11 days for satisfied segments
- **2,807 Champion customers** generate disproportionate R$1.65M revenue

---

## ⚙️ Setup & Installation

```bash
# clone the repo
git clone https://github.com/harik1508/ecommerce-sales-intelligence.git
cd ecommerce-sales-intelligence

# install dependencies
pip install -r requirements.txt

# set up environment variables
cp .env.example .env
# fill in your DB credentials, AWS keys, Groq API key

# run the ETL pipeline
python etl/pipeline.py

# start the churn API
uvicorn api.app:app --reload

# launch the AI agent
streamlit run agent/app.py
```

---

## 📈 Dashboard Links

- 🔗 Tableau Public: [View Dashboard](https://public.tableau.com/views/E-CommerceSalesIntelligenceDashboard_17828018704850/E-CommerceSalesIntelligenceDashboard?:language=en-GB&:sid=&:redirect=auth&:display_count=n&:origin=viz_share_link)

---

## 👤 Author

**Muthyam Harish Kumar**  
Data Analyst | AI/ML Engineer  
📧 harishk123mhk@gmail.com  
🔗 [LinkedIn](https://www.linkedin.com/in/muthyam-harish-kumar-1b270b232/)
```
