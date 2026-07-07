import os
import time
import sqlite3
import argparse
import requests
import pandas as pd
import urllib3
from datetime import datetime, timedelta

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

from dotenv import load_dotenv
load_dotenv()
API_KEY = os.getenv("NEWS_API_KEY")

def build_query(keywords):
    return keywords

def call_api(query, days=30, page=1, page_size=100):
    url = "https://newsapi.org/v2/everything"

    end_date = datetime.today()
    start_date = end_date - timedelta(days=days)

    params = {
        "q": query,
        "from": start_date.strftime("%Y-%m-%d"),
        "to": end_date.strftime("%Y-%m-%d"),
        "language": "en",
        "sortBy": "publishedAt",
        "pageSize": page_size,
        "page": page,
        "apiKey": API_KEY
    }

    try:
        response = requests.get(url, params=params, verify=False)
        if response.status_code != 200:
            print("Error:", response.text)
            return None

        return response.json()

    except Exception as e:
        print("Request failed:", e)
        return None


def parse_results(response):
    articles = response.get("articles", [])
    rows = []

    for article in articles:
        rows.append({
            "date": article["publishedAt"],
            "title": article["title"],
            "source": article["source"]["name"],
            "url": article["url"]
        })

    df = pd.DataFrame(rows)
    df["date"] = pd.to_datetime(df["date"]).dt.date

    return df


def clean_results(df):
    if df.empty:
        return df

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["title", "url"])
    df = df.drop_duplicates(subset=["url"])
    df = df.sort_values(by="date", ascending=False)
    df = df.reset_index(drop=True)
    return df

def store_results_sqlite(df, db_name="news.db"):
    conn = sqlite3.connect(db_name)

    conn.execute("""
    CREATE TABLE IF NOT EXISTS articles (
        date TEXT,
        title TEXT,
        source TEXT,
        url TEXT UNIQUE
    )
    """)

    for _, row in df.iterrows():
        conn.execute("""
        INSERT OR IGNORE INTO articles (date, title, source, url)
        VALUES (?, ?, ?, ?)
        """, (str(row["date"]), row["title"], row["source"], row["url"]))

    conn.commit()
    conn.close()

    print(f"Saved to SQLite database: {db_name}")


def store_results_csv(df, filename="headlines.csv"):
    if os.path.exists(filename):
        df.to_csv(filename, mode="a", header=False, index=False)
    else:
        df.to_csv(filename, index=False)

def fetch_all(keywords, days=30, page_size=20, max_pages=15):
    query = build_query(keywords)
    all_data = []

    for page in range(1, max_pages + 1):
        response = call_api(query, days=days, page=page, page_size=page_size)
        if response is None:
            continue
        df = parse_results(response)

        if not df.empty:
            all_data.append(df)
        time.sleep(1)
        
    if not all_data:
        return pd.DataFrame(columns=["date", "title", "source", "url"])
    final_df = pd.concat(all_data, ignore_index=True)
    final_df = clean_results(final_df)

    return final_df

def run_sql_examples(db_name="news.db"):
    conn = sqlite3.connect(db_name)

    print("\n--- SELECT ---")
    rows = conn.execute("SELECT * FROM articles LIMIT 5").fetchall()
    for row in rows:
        print(row)

    print("\n--- WHERE ---")
    rows = conn.execute("""     
    SELECT title, source
    FROM articles
    WHERE title LIKE '%oil%'
    LIMIT 5
    """).fetchall()
    for row in rows:
        print(row)

    print("\n--- GROUP BY DATE ---")
    rows = conn.execute("""
        SELECT date(date) AS day, COUNT(*) 
        FROM articles
        GROUP BY day
        ORDER BY day
    """).fetchall()
    for row in rows:
        print(row)
    conn.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    parser.add_argument("--query", type=str, required=True)
    parser.add_argument("--days", type=int, default=30)

    args = parser.parse_args()

    final_df = fetch_all(args.query, args.days)

    print(final_df.head())
    print("Total rows:", len(final_df))
    store_results_csv(final_df)
    store_results_sqlite(final_df)
    run_sql_examples("news.db")
    