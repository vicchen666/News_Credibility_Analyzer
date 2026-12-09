import requests
from bs4 import BeautifulSoup
from src.log import Log
import json
from src.database import Database

def get_news_data_api(api_key, news, domain_url, min_articles=10, analyze=False, tag=None):
    url = "https://newsdata.io/api/1/latest?apikey=" + api_key + "&domainurl=" + domain_url
    if tag:
        url += "&tag=" + tag
    database = Database()
    data = []
    next_page = ""
    page = 0

    while True:
        Log.info(f"Fetching page {page + 1}...")
        if next_page:
            response = requests.get(url + "&page=" + next_page)
        else:
            response = requests.get(url)

        if response.status_code != 200:
            Log.error(f"Failed to fetch data from API. Status code: {response.status_code}")
            break

        Log.info(f"Successfully fetched page {page + 1}.")
        result = response.json()

        for article in result['results']:
            # If the article already exists in the database, skip it
            if database.in_database(news, article['link']):
                Log.info(f"Article already exists in database: {article['title']}")
                continue

            data.append(article)

        next_page = result.get('nextPage', None)
        if not next_page:
            break

        if len(data) >= min_articles:
            break

        page += 1

    return data

def get_news_data_database(news, min_articles=10, analyze=False, tag=None):
    database = Database()
    data = []
    articles = database.get_articles(news)
    for article in articles:
        if analyze:
            # If analyze is True, only include articles that have not been analyzed yet
            if article.get('analysis') is None:
                data.append(article)

        if len(data) >= min_articles:
            break

    return data

def get_news_data(api_key, min_articles=10, analyze=False, tag=None):
    with open("data/news.json", "r", encoding="utf-8") as f:
        news = json.load(f)

    content = {}
    for news_item in news:
        Log.info(f"Fetching news from {news[news_item]['name']}...")
        if news_item != "ebc":
            Log.debug(f"Skipping {news_item} as it is not 'ebc'.")
            continue

        content[news_item] = []
        news_data = news[news_item]
        domain = news_data['url']

        # Fetch articles from the database first
        data = get_news_data_database(news_item, min_articles=min_articles, analyze=analyze, tag=tag)
        if data:
            Log.info(f"Found {len(data)} articles in database for {news_data['name']}.")
        else:
            Log.info(f"No articles found in database for {news_data['name']}.")

        content[news_item].extend(data)
        if len(content[news_item]) >= min_articles:
            continue  # Skip API fetch if already have enough articles from the database

        # Fetch articles from the API if needed
        Log.info(f"Fetching news from API for {news_data['name']}...")
        data = get_news_data_api(api_key, news_item, domain, min_articles=min_articles - len(content[news_item]), analyze=analyze, tag=tag)
        Log.info(f"Fetched {len(data)} articles from API for {news_data['name']}.")

        if not data:
            Log.error(f"No articles found for {news_data['name']}.")
            continue

        handler = get_handler(news_item)
        for article in data:
            Log.info(f"Processing article: {article['title']}")
            article_text = handler(article['link'])

            if not article_text:
                Log.error(f"Failed to extract text for article: {article['title']}")
                continue

            content[news_item].append({
                "title": article['title'],
                "date": article['pubDate'],
                "author": article['creator'] or "Unknown",
                "url": article['link'],
                "text": article_text,
                "categories": article['category'],
            })

    return content

def get_news_soup(url):
    response = requests.get(url)
    if response.status_code != 200:
        Log.error(f"Failed to fetch data from {url}. Status code: {response.status_code}")
        return None
    Log.info(f"Successfully fetched data from {url}.")
    soup = BeautifulSoup(response.text, 'html.parser')
    return soup

def get_handler(news):
    return HANDLERS[news]

def tvbs(url):
    soup = get_news_soup(url)

def ltn(url):
    soup = get_news_soup(url)

def pts(url):
    soup = get_news_soup(url)

def ftv(url):
    soup = get_news_soup(url)

def ebc(url):
    soup = get_news_soup(url)
    if not soup:
        Log.error(f"Failed to fetch news from {url}.")
        return None

    content = soup.find("div", class_="article_content")

    if not content:
        Log.error(f"Failed to find article content in the HTML of {url}.")
        return None

    for ad in content.select(".inline_text, .inline_box, .ad_box"):
        ad.decompose()
        Log.info(f"Removed {ad.get_text(strip=True) or 'an AD'} in the article content of {url}.")

    # Remove ★延伸閱讀★: Removes <p> if theres a <a href="start with https://news.ebc.net.tw">
    for p in content.find_all("p"):
        a_tag = p.find("a", href=True)
        if a_tag and a_tag['href'].startswith("https://news.ebc.net.tw"):
            Log.info(f"Removed {p.get_text(strip=True)} in the article content of {url}.")
            p.decompose()

    text = content.get_text(strip=True)

    return text

HANDLERS = {
    "tvbs": tvbs,
    "ltn": ltn,
    "pts": pts,
    "ftv": ftv,
    "ebc": ebc,
}