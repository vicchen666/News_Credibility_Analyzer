import requests
from bs4 import BeautifulSoup
from src.log import Log
import json

def get_news_data(api_key, domain_url, max_pages=5):
    url = "https://newsdata.io/api/1/latest?apikey=" + api_key + "&domainurl=" + domain_url

    data = []
    next_page = ""
    for page in range(max_pages):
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
        data.extend(result['results'])

        next_page = result.get('nextPage', None)
        if not next_page:
            break

    return data

def get_data(api_key, max_pages=5):
    with open("data/news.json", "r", encoding="utf-8") as f:
        news = json.load(f)

    full_data = {}
    for news_item in news:
        if news_item != "ebc":
            Log.debug(f"Skipping {news_item} as it is not 'ebc'.")
            continue
        news_data = news[news_item]
        domain = news_data['url']
        Log.info(f"Fetching {news_data['name']} news from {domain}...")
        data = get_news_data(api_key, domain, max_pages=max_pages)
        Log.info(f"Fetched {len(data)} articles from {domain}.")

        if data:
            full_data[news_item] = data

    return full_data

def get_news(url):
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
    soup = get_news(url)

def ltn(url):
    soup = get_news(url)

def pts(url):
    soup = get_news(url)

def ftv(url):
    soup = get_news(url)

def ebc(url):
    soup = get_news(url)

    content = soup.find("div", class_="article_content")

    if not content:
        Log.warning(f"Failed to find article content in the HTML of {url}.")
        return None

    for ad in content.select(".inline_text, .inline_box, .ad_box"):
        ad.decompose()
        Log.debug(f"Removed {ad.get_text(strip=True) or 'an AD'} in the article content of {url}.")

    # Remove ★延伸閱讀★: Removes <p> if theres a <a href="start with https://news.ebc.net.tw">
    for p in content.find_all("p"):
        a_tag = p.find("a", href=True)
        if a_tag and a_tag['href'].startswith("https://news.ebc.net.tw"):
            Log.debug(f"Removed {p.get_text(strip=True)} in the article content of {url}.")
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