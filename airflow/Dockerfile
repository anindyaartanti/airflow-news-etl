FROM apache/airflow:2.9.1-python3.11

USER root
RUN apt-get update && apt-get install -y libpq-dev gcc && rm -rf /var/lib/apt/lists/*

USER airflow
RUN pip install --no-cache-dir \
    requests \
    psycopg2-binary \
    textblob