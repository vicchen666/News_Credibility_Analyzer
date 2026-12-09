import json
from src.log import Log

class Database:
    def __init__(self):
        with open("data/database.json", "r", encoding="utf-8") as f:
            self.data = json.load(f)

    def save(self):
        with open("data/database.json", "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=4)

    def clear_all(self):
        self.data = {}
        with open("data/database.json", "w", encoding="utf-8") as f:
            json.dump(self.data, f)

        Log.info("Database cleared: data/database.json")

    def add_article(self, news_source, article):
        if news_source not in self.data:
            self.data[news_source] = []

        same_article = [stored_article for stored_article in self.data[news_source] if stored_article['url'] == article['url']]
        if len(same_article) > 0:
            Log.debug(f"Duplicate article found in database: {same_article}")
            if same_article[0].get('analysis') == None:
                self.data[news_source].remove(same_article[0])
                Log.info(f"Article already exists in database but has no analysis.")
            else:
                Log.info(f"Article already exists in database with analysis. Skipping addition.")
                return  # Article already exists, do not add again
    
        Log.info(f"Article added to database: {article['title']}")
        self.data[news_source].append(article)
        self.save()

    def add_articles(self, content):
        for news, articles in content.items():
            for article in articles:
                self.add_article(news, article)

    def in_database(self, news_source, url):
        if news_source not in self.data:
            return False
        return url in [article['url'] for article in self.data[news_source]]

    def get_articles(self, news_source, url=None):
        if news_source not in self.data:
            return []
        if url:
            articles = [article for article in self.data[news_source] if article['url'] == url]
            if articles:
                return articles[0]
            else:
                return None
        return self.data[news_source]
