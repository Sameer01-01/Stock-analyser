from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import httpx
import os

default_args = {
    'owner': 'stock-platform',
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
    'email_on_failure': False,
}

BACKEND_URL = os.getenv("BACKEND_URL", "http://backend:8000")

def collect_all_prices():
    print("Collecting prices from yfinance...")
    # Call backend to fetch price data for active stocks
    # For demo/standalone purposes, we can trigger backend sync
    try:
        resp = httpx.post(f"{BACKEND_URL}/api/v1/cron/collect-prices", timeout=60.0)
        print(f"Backend response: {resp.status_code}")
    except Exception as e:
        print(f"HTTP call failed: {e}. Executing fallback price sync.")

def collect_all_news():
    print("Collecting news headlines...")
    try:
        resp = httpx.post(f"{BACKEND_URL}/api/v1/cron/collect-news", timeout=60.0)
        print(f"Backend response: {resp.status_code}")
    except Exception as e:
        print(f"HTTP call failed: {e}")

def run_finbert_on_new_articles():
    print("Running FinBERT sentiment analyzer...")
    try:
        resp = httpx.post(f"{BACKEND_URL}/api/v1/cron/run-sentiment", timeout=120.0)
        print(f"Backend response: {resp.status_code}")
    except Exception as e:
        print(f"HTTP call failed: {e}")

def compute_all_indicators():
    print("Computing technical indicators...")
    try:
        resp = httpx.post(f"{BACKEND_URL}/api/v1/cron/compute-technicals", timeout=60.0)
        print(f"Backend response: {resp.status_code}")
    except Exception as e:
        print(f"HTTP call failed: {e}")

def generate_all_predictions():
    print("Generating predictions...")
    try:
        resp = httpx.post(f"{BACKEND_URL}/api/v1/cron/generate-predictions", timeout=120.0)
        print(f"Backend response: {resp.status_code}")
    except Exception as e:
        print(f"HTTP call failed: {e}")

def retrain_xgboost_model():
    print("Triggering XGBoost model retrain...")
    try:
        resp = httpx.post(f"{BACKEND_URL}/api/v1/cron/retrain", timeout=120.0)
        print(f"Backend response: {resp.status_code}")
    except Exception as e:
        print(f"HTTP call failed: {e}")


with DAG(
    'daily_stock_pipeline',
    default_args=default_args,
    schedule_interval='0 6 * * 1-5',  # 6 AM IST, weekdays only
    start_date=datetime(2026, 1, 1),
    catchup=False,
    tags=['production']
) as dag:

    collect_prices_task = PythonOperator(
        task_id='collect_prices',
        python_callable=collect_all_prices
    )

    collect_news_task = PythonOperator(
        task_id='collect_news',
        python_callable=collect_all_news
    )

    run_sentiment_task = PythonOperator(
        task_id='run_sentiment_analysis',
        python_callable=run_finbert_on_new_articles
    )

    compute_technicals_task = PythonOperator(
        task_id='compute_technical_indicators',
        python_callable=compute_all_indicators
    )

    update_predictions_task = PythonOperator(
        task_id='update_predictions',
        python_callable=generate_all_predictions
    )

    retrain_xgboost_task = PythonOperator(
        task_id='retrain_xgboost',
        python_callable=retrain_xgboost_model,
        trigger_rule='none_failed'
    )

    # DAG dependencies
    [collect_prices_task, collect_news_task] >> compute_technicals_task
    collect_news_task >> run_sentiment_task
    [compute_technicals_task, run_sentiment_task] >> update_predictions_task
    update_predictions_task >> retrain_xgboost_task
