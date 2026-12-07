import os
from dotenv import load_dotenv
import json
from src.log import Log
import src.news_web_handler as news_web_handler
import src.analyze as analyze
load_dotenv()

def save_data_to_file(data, filename="output/output.txt"):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def main():
    Log.clear_log()
    newsdata_api_key = os.getenv("NEWSDATA_API_KEY")
    gemini_api_key = os.getenv("GEMINI_API_KEY")
    categories = ["politics", "crime"]

    data = news_web_handler.get_data(newsdata_api_key, max_pages=1)
    content = {}
    for news, articles in data.items():
        if news != "ebc":
            Log.debug(f"Skipping {news} as it is not 'ebc'.")
            continue
        handler = news_web_handler.get_handler(news)
        for article in articles:
            article_title = article['title']
            Log.debug(f"Processing article: {article_title}")
            article_text = handler(article['link'])
            if content.get(news) is None:
                content[news] = []
            content[news].append({
                "title": article['title'],
                "date": article['pubDate'],
                "link": article['link'],
                "text": article_text,
                "categories": article['category'],
            })

    for news, articles in content.items():
        Log.info(f"Analyzing articles for {news}...")
        for article in articles:
            analysis_result = analyze.analyze_news(article, gemini_api_key)
            article['analysis'] = analysis_result
            Log.info(f"Analysis completed for article: {article['title']}")
    
    # print(data)
    save_data_to_file(content)
if __name__ == "__main__":
    main()
