import requests
import os
from dotenv import load_dotenv
import json
load_dotenv()

class Log:
    @staticmethod
    def info(message):
        print(f"INFO: {message}")

    @staticmethod
    def error(message):
        print(f"ERROR: {message}")

def get_news(api_key, domain_url, max_pages=5):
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

def get_data(newsdata_api_key, max_pages=5):
    with open("news.json", "r", encoding="utf-8") as f:
        news = json.load(f)

    full_data = {}
    for news_item in news:
        news_data = news[news_item]
        domain = news_data['url']
        Log.info(f"Fetching {news_data['name']} news from {domain}...")
        data = get_news(newsdata_api_key, domain, max_pages=max_pages)
        Log.info(f"Fetched {len(data)} articles from {domain}.")

        if data:
            full_data[news_data['name']] = data

    return full_data

def main():
    newsdata_api_key = os.getenv("NEWSDATA_API_KEY")
    data = get_data(newsdata_api_key, max_pages=1)
    # print(data)

if __name__ == "__main__":
    main()
