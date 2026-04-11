import os
import requests
import psycopg2
from textblob import TextBlob


def fetch_news(query: str = "artificial intelligence", page_size: int = 20) -> list:
    """Extract: ambil berita dari NewsAPI"""
    url = "https://newsapi.org/v2/everything"
    params = {
        "q": query,
        "pageSize": page_size,
        "sortBy": "publishedAt",
        "language": "en",
        "apiKey": os.environ["NEWS_API_KEY"],
    }
    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
    data = response.json()

    if data.get("status") != "ok":
        raise Exception(f"NewsAPI error: {data.get('message')}")

    return data.get("articles", [])


def get_sentiment(text: str) -> dict:
    if not text:
        return {"sentiment": "neutral", "polarity": 0.0}
    
    polarity = TextBlob(text).sentiment.polarity
    
    if polarity > 0.1:
        label = "positive"
    elif polarity < -0.1:
        label = "negative"
    else:
        label = "neutral"
    
    return {"sentiment": label, "polarity": round(polarity, 4)}


def transform(articles: list) -> list:
    cleaned = []
    for a in articles:
        if not a.get("title") or a["title"] == "[Removed]":
            continue
        
        text = f"{a.get('title', '')} {a.get('description', '')}"
        senti = get_sentiment(text)

        cleaned.append({
            "source_name":  a.get("source", {}).get("name"),
            "author":       a.get("author"),
            "title":        a["title"],
            "description":  a.get("description"),
            "url":          a.get("url"),
            "published_at": a.get("publishedAt"),
            "content":      a.get("content"),
            "sentiment":    senti["sentiment"],
            "polarity":     senti["polarity"],
        })
    return cleaned


def load(articles: list) -> int:
    """Load: simpan ke PostgreSQL"""
    conn = psycopg2.connect(
        host=os.environ["POSTGRES_HOST"],
        port=os.environ["POSTGRES_PORT"],
        dbname="news_db",
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
    )
    cur = conn.cursor()
    inserted = 0
    for a in articles:
        cur.execute("""
            INSERT INTO articles 
                (source_name, author, title, description, url, published_at, content, sentiment, polarity)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (url) DO NOTHING
        """, (
            a["source_name"], a["author"], a["title"],
            a["description"], a["url"], a["published_at"], a["content"],
            a["sentiment"], a["polarity"]   # ← baru
        ))
        inserted += cur.rowcount
    conn.commit()
    cur.close()
    conn.close()
    return inserted


def run_etl(query: str = "artificial intelligence"):
    print(f"[ETL] Fetching news for: {query}")
    raw      = fetch_news(query)
    articles = transform(raw)
    count    = load(articles)
    print(f"[ETL] Inserted {count} new articles.")