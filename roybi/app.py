import os
import requests
from flask import Flask, render_template, jsonify
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

API_KEY = os.getenv("NEWSDATA_API_KEY", "pub_075bc65f9bbb4047af541f98847f411a")
NEWS_API_URL = f"https://newsdata.io/api/1/latest?apikey={API_KEY}"


def detect_rtl(text):
    """Detect if text contains RTL characters (Hebrew, Arabic, etc.)"""
    if not text:
        return False
    rtl_chars = set(range(0x0590, 0x05FF))  # Hebrew
    rtl_chars.update(range(0x0600, 0x06FF))  # Arabic
    return any(ord(char) in rtl_chars for char in text)


def fetch_news(language=None, country=None):
    """Fetch news from NewsData.io API"""
    url = NEWS_API_URL
    if language:
        url += f"&language={language}"
    if country:
        url += f"&country={country}"

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()

        if data.get("status") == "success":
            articles = data.get("results", [])
            for article in articles:
                title = article.get("title", "")
                description = article.get("description", "")
                article["is_rtl"] = detect_rtl(title) or detect_rtl(description)
            return articles
        return []
    except requests.RequestException as e:
        print(f"Error fetching news: {e}")
        return []


@app.route("/")
def index():
    articles = fetch_news()
    return render_template("index.html", articles=articles)


@app.route("/news/english")
def english_news():
    articles = fetch_news(language="en")
    return render_template("index.html", articles=articles, filter_name="English")


@app.route("/news/hebrew")
def hebrew_news():
    articles = fetch_news(language="he")
    return render_template("index.html", articles=articles, filter_name="Hebrew")


@app.route("/api/news")
def api_news():
    articles = fetch_news()
    return jsonify({"status": "success", "results": articles})


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(debug=True)
