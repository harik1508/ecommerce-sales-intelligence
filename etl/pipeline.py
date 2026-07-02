import sys
import os
import logging
from datetime import datetime

# set up logging — saves a log file every time pipeline runs
log_file = f"etl/logs/pipeline_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s — %(message)s",
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler(sys.stdout)
    ]
)

sys.path.append(os.path.abspath("."))

from etl.extract.extract import extract_all
from etl.transform.transform import transform_all
from etl.load.load import load_all

def run_pipeline():
    logging.info("=" * 50)
    logging.info("ETL PIPELINE STARTED")
    logging.info("=" * 50)

    # EXTRACT
    logging.info("\nSTAGE 1 — EXTRACT")
    raw_data = extract_all()

    # TRANSFORM
    logging.info("\nSTAGE 2 — TRANSFORM")
    cleaned_data = transform_all(raw_data)

    # LOAD
    logging.info("\nSTAGE 3 — LOAD")
    load_all(cleaned_data)

    logging.info("\n" + "=" * 50)
    logging.info("ETL PIPELINE COMPLETED SUCCESSFULLY")
    logging.info("=" * 50)

if __name__ == "__main__":
    run_pipeline()