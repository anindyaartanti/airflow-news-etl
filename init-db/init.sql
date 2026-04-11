CREATE DATABASE news_db;

\c news_db;

CREATE TABLE IF NOT EXISTS articles (
    id           SERIAL PRIMARY KEY,
    source_name  TEXT,
    author       TEXT,
    title        TEXT NOT NULL,
    description  TEXT,
    url          TEXT UNIQUE,
    published_at TIMESTAMPTZ,
    content      TEXT,
    sentiment    VARCHAR(10),    -- 'positive', 'negative', 'neutral'
    polarity     FLOAT,          -- nilai -1.0 sampai 1.0
    fetched_at   TIMESTAMPTZ DEFAULT NOW()
);