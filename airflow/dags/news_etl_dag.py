from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import sys

sys.path.insert(0, "/opt/airflow/etl")
from news_etl import run_etl

default_args = {
    "owner": "airflow",
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="news_etl_pipeline",
    default_args=default_args,
    description="ETL pipeline berita AI dari NewsAPI ke PostgreSQL",
    schedule_interval="@hourly",
    start_date=datetime(2026, 1, 1),
    catchup=False,
    tags=["news", "etl", "ai"],
) as dag:

    fetch_ai_news = PythonOperator(
        task_id="etl_ai_news",
        python_callable=run_etl,
        op_kwargs={"query": "artificial intelligence"},
    )

    fetch_ai_news