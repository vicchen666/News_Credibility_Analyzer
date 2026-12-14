import requests
from bs4 import BeautifulSoup
from src.log import Log
import json
from src.database import Database
from src.summary import Summary
from src.analyze import Analyze

def get_news_data_api(api_key, news_source, domain_url, min_articles=10, tag=None):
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
            if database.in_database(news_source, article['link']):
                Log.info(f"Article already exists in database: {article['title']}")
                continue

            data.append(article)

        next_page = result.get('nextPage', None)
        if not next_page:
            Log.info(f"No more pages to fetch from API for {news_source}.")
            break

        if len(data) >= min_articles:
            break

        page += 1

    return data

def get_news_data_database(news_source, min_articles=10, analyze=False, tag=None):
    database = Database()
    data = []
    articles = database.get_articles(news_source)
    for article in articles:
        if analyze:
            if tag and tag not in article.get('categories', []):
                continue

            # If analyze is True, only include articles that have not been analyzed yet
            if article.get('analysis') is None:
                data.append(article)

        if len(data) >= min_articles:
            break

    return data

def get_news_data(api_key, min_articles=10, analyze=False, tag=None, news_sources=[]):
    with open("data/data.json", "r", encoding="utf-8") as f:
        news_sources_data = json.load(f).get("news_sources", {})

    content = {}
    for news_source in news_sources_data:
        if news_source not in news_sources:
            continue

        Log.info(f"Fetching news from {news_sources_data[news_source]['name']}...")
        # if news_source != "ftv":
        #     Log.debug(f"Skipping {news_source} as it is not 'ftv'.")
        #     continue

        content[news_source] = []
        news_source_data = news_sources_data[news_source]
        domain = news_source_data['url']

        # Fetch articles from the database first
        data = get_news_data_database(news_source, min_articles=min_articles, analyze=analyze, tag=tag)
        if data:
            Log.info(f"Found {len(data)} articles in database for {news_source_data['name']}.")
        else:
            Log.info(f"No articles found in database for {news_source_data['name']}.")

        content[news_source].extend(data)
        if len(content[news_source]) >= min_articles:
            continue  # Skip API fetch if already have enough articles from the database

        # Fetch articles from the API if needed
        Log.info(f"Fetching news from API for {news_source_data['name']}...")
        data = get_news_data_api(api_key, news_source, domain, min_articles=min_articles - len(content[news_source]), tag=tag)
        Log.info(f"Fetched {len(data)} articles from API for {news_source_data['name']}.")

        if not data:
            Log.error(f"No articles found for {news_source_data['name']}.")
            continue

        handler = NewsWebHandler.get_handler(news_source)
        for article in data:
            Log.info(f"Processing article: {article['title']}")
            article_text = handler(article['link'])

            if not article_text:
                Log.error(f"Failed to extract text for article: {article['title']}")
                continue

            if len(article_text) < 100:
                Log.warning(f"Article text is too short for analysis. Article title: {article['title']}")
                continue

            content[news_source].append({
                "title": article['title'],
                "date": article['pubDate'],
                "author": article['creator'] or "Unknown",
                "url": article['link'],
                "text": article_text,
                "categories": article['category'],
            })

    return content

def process_news_data(
        analyze_enabled=True,
        category=None,
        model=None,
        retry_times=0,
        retry_delay=0,
        summary_enabled=True,
        min_articles=50,
        news_sources=None,
        newsdata_api_key=None,
        gemini_api_key=None):
    analyze = Analyze(gemini_api_key, model=model)
    database = Database()

    content = get_news_data(newsdata_api_key, min_articles=min_articles, analyze=analyze_enabled, tag=category, news_sources=news_sources)
    Log.info(f"Total articles fetched: {sum(len(articles) for articles in content.values())}")
    if sum(len(articles) for articles in content.values()) == 0:
        Log.error("No news from the news API or database.\nProbably the API quota has been reached. Please try again later.")
        return

    if analyze_enabled:
        analyze.analyze_news(content, retry_times=retry_times, retry_delay=retry_delay)
    else:
        Log.info("Analysis is disabled. Skipping analysis step.")
        for articles in content.values():
            for article in articles:
                article['analysis'] = None

    if summary_enabled:
        Summary.clear_summary()
        summary_results = Summary.summarize(content, category=category)
        if category:
            title = f"Summary Results for Category: {category} in The Fetched Articles"
        else:
            title = "Summary Results in The Fetched Articles"

        Summary.save_summary(summary_results, title=title)

    database.add_articles(content)

class NewsWebHandler:
    @staticmethod
    def get_handler(news_source):
        HANDLERS = {
            "tvbs": NewsWebHandler.tvbs,
            "ltn": NewsWebHandler.ltn,
            "pts": NewsWebHandler.pts,
            "ftv": NewsWebHandler.ftv,
            "ebc": NewsWebHandler.ebc,
            "setn": NewsWebHandler.setn
        }
        return HANDLERS[news_source]

    @staticmethod
    def get_news_soup(url):
        response = requests.get(url)
        response.encoding = 'utf-8'
        if response.status_code != 200:
            Log.error(f"Failed to fetch data from {url}. Status code: {response.status_code}")
            return None
        Log.info(f"Successfully fetched data from {url}.")
        soup = BeautifulSoup(response.text, 'html.parser')

        return soup

    @staticmethod
    def tvbs(url):
        soup = NewsWebHandler.get_news_soup(url)
        if not soup:
            Log.error(f"Failed to fetch news from {url}.")
            return None

        content = soup.find("div", class_="article-editor-content")

        if not content:
            Log.error(f"Failed to find article content in the HTML of {url}.")
            return None

        text_parts = []

        for element in content.find_all(["p", "h2"], recursive=True):
            text = element.get_text(strip=True)

            if text:
                text_parts.append(text)

        text = "".join(text_parts)

        # Remove 延伸閱讀： and the following text if it exists
        if "延伸閱讀：" in text:
            removed_text = text.split("延伸閱讀：")[1].strip()
            text = text.split("延伸閱讀：")[0].strip()
            Log.info(f"Removed 延伸閱讀：{removed_text} in the article content of {url}.")

        return text

    @staticmethod
    def ltn(url):
        soup = NewsWebHandler.get_news_soup(url)
        if not soup:
            Log.error(f"Failed to fetch news from {url}.")
            return None

        try:
            if "news.ltn.com.tw" in url:
                content = soup.find("div", class_="text boxTitle boxText")
            elif "ent.ltn.com.tw" in url:
                content = soup.find_all("div", class_="text")[-1]
            elif "sports.ltn.com.tw" in url:
                content = soup.find_all("div", class_="text")[-1]
            elif "talk.ltn.com.tw" in url:
                content = soup.find_all("div", class_="text")[-1]
            elif "health.ltn.com.tw" in url:
                content = soup.find_all("div", class_="text boxTitle boxText")[-1]
            elif "ai.ltn.com.tw" in url:
                content = soup.find_all("div", class_="aic-art__body")[-1]
            else:
                content = soup.find_all("div", class_="text")[-1]
                Log.warning(f"Unknown LTN news category for URL: {url}. Using the last 'div.text' element as a fallback.")

        except IndexError:
            Log.error(f"Failed to find article content in the HTML of {url}.")
            return None

        if not content:
            Log.error(f"Failed to find article content in the HTML of {url}.")
            return None

        text_parts = []

        for element in content.find_all("p"):
            classes = element.get("class", [])

            skip_classes = [
                "before_ir",
                "after_ir",
                "appE1121"
            ]

            if any(c in classes for c in skip_classes):
                Log.info(f"Skipped {element.get_text(strip=True) or 'an element with class ' + ', '.join(classes)} in the article content of {url}.")
                continue

            text = element.get_text(strip=True)

            text_parts.append(text)

        text = "".join(text_parts)

        return text

    @staticmethod
    def pts(url):
        soup = NewsWebHandler.get_news_soup(url)
        if not soup:
            Log.error(f"Failed to fetch news from {url}.")
            return None

        content = soup.find("div", class_="post-article")

        if not content:
            Log.error(f"Failed to find article content in the HTML of {url}.")
            return None

        text = content.get_text(strip=True)

        return text

    @staticmethod
    def ftv(url):
        soup = NewsWebHandler.get_news_soup(url)
        if not soup:
            Log.error(f"Failed to fetch news from {url}.")
            return None

        content = soup.find("div", id="newscontent")

        if not content:
            Log.error(f"Failed to find article content in the HTML of {url}.")
            return None

        text_parts = []

        preface = soup.find("div", id="preface")
        text_parts.append(preface.get_text(strip=True) if preface else "")

        for element in content.find_all(["p", "h2"]):
            text = element.get_text(strip=True)

            if text:
                text_parts.append(text)

        text = "".join(text_parts)

        return text

    @staticmethod
    def ebc(url):
        soup = NewsWebHandler.get_news_soup(url)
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

    @staticmethod
    def setn(url):
        soup = NewsWebHandler.get_news_soup(url)
        if not soup:
            Log.error(f"Failed to fetch news from {url}.")
            return None

        content = soup.find("div", id="newsContent")

        if not content:
            Log.error(f"Failed to find article content in the HTML of {url}.")
            return None

        text_parts = []

        for element in content.find_all("p"):
            text = element.get_text(strip=True)

            if text:
                text_parts.append(text)

        text = "".join(text_parts)

        return text
