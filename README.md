# News ETL Pipeline

Pipeline ETL otomatis untuk mengambil berita seputar **Artificial Intelligence** dari NewsAPI, memproses sentimen, dan menyimpannya ke PostgreSQL.

---

## Arsitektur

```
NewsAPI
   ↓ fetch_news()
Raw JSON Articles
   ↓ transform()
   • Filter artikel tidak valid
   • Flatten struktur nested
   • Analisis sentimen
   ↓ load()
PostgreSQL (tabel articles)
   ↑
Apache Airflow Scheduler (setiap jam)

```

---

## Struktur Project

```
airflow-news-etl/
├── .env                        # tidak di-commit
├── .gitignore
├── .dockerignore
├── docker-compose.yml
├── airflow/
│   ├── Dockerfile
│   └── dags/
│       └── news_etl_dag.py     # DAG Airflow
├── etl/
│   └── news_etl.py             # ETL
└── init-db/
    └── init.sql                # Schema tabel PostgreSQL
```

---

## Cara Menjalankan

### 1. Clone Repository

```bash
git clone https://github.com/anindyaartanti/airflow-news-etl
cd airflow-news-etl
```

### 2. Isi File `.env`

```env
NEWS_API_KEY=api_key

POSTGRES_USER=airflow
POSTGRES_PASSWORD=airflow
POSTGRES_DB=airflow

AIRFLOW__CORE__FERNET_KEY=fernet_key
```

Generate Fernet Key:
```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

### 3. Jalankan Docker Compose

```bash
docker compose up --build -d
```

### 4. Akses Airflow UI

Buka browser → `http://localhost:8080`

| Field | Value |
|---|---|
| Username | `admin` |
| Password | `admin` |

---

## 🗄️ Skema Database

Tabel: `articles` di database `news_db`

| Kolom | Tipe | Keterangan |
|---|---|---|
| `id` | SERIAL | Primary key |
| `source_name` | TEXT | Nama media (CNN, BBC, dll) |
| `author` | TEXT | Nama penulis |
| `title` | TEXT | Judul artikel |
| `description` | TEXT | Ringkasan singkat |
| `url` | TEXT | Link artikel (unique) |
| `published_at` | TIMESTAMPTZ | Tanggal terbit |
| `content` | TEXT | Isi artikel |
| `sentiment` | VARCHAR | `positive` / `negative` / `neutral` |
| `polarity` | FLOAT | Skor sentimen (-1.0 sampai 1.0) |
| `fetched_at` | TIMESTAMPTZ | Waktu data diambil |

---

## Konfigurasi DAG

| Parameter | Value |
|---|---|
| DAG ID | `news_etl_pipeline` |
| Topik | `artificial intelligence` |
| Jadwal | `@hourly` |
| Retry | 1x (delay 5 menit) |

---