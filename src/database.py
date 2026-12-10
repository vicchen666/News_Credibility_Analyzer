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
        num_articles = sum(len(articles) for articles in self.data.values())
        self.data = {}
        self.save()

        Log.info(f"Removed all {num_articles} articles from the database.")

        return num_articles

    def clear(self, news_sources=None):
        num_articles = 0

        for news_source in news_sources:
            if news_source in self.data:
                num_articles += len(self.data[news_source])
                Log.info(f"Cleared {len(self.data[news_source])} articles from news source: {news_source}.")

                del self.data[news_source]
            else:
                Log.warning(f"News source '{news_source}' not found in database.")

        self.save()
        Log.info(f"Removed a total of {num_articles} articles from {', '.join(news_sources)}.")

        return num_articles

    def add_article(self, news_source, article):
        if news_source not in self.data:
            self.data[news_source] = []

        same_article = [stored_article for stored_article in self.data[news_source] if stored_article['url'] == article['url']]
        if len(same_article) > 0:
            # Log.debug(f"Duplicate article found in database: {same_article}")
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

    def get_num_articles(self):
        analyzed_articles = {}
        not_analyzed_articles = {}

        for news, articles in self.data.items():
            analyzed_articles[news] = []
            not_analyzed_articles[news] = []
            for article in articles:
                if article.get('analysis') is None:
                    not_analyzed_articles[news].append(article)
                else:
                    analyzed_articles[news].append(article)

        return_dict = {}
        for news in self.data.keys():
            return_dict[news] = {
                "total": len(analyzed_articles[news]) + len(not_analyzed_articles[news]),
                "analyzed": len(analyzed_articles[news]),
                "not_analyzed": len(not_analyzed_articles[news])
            }

        return_dict['total'] = {
            "total": sum(len(articles) for articles in self.data.values()),
            "analyzed": sum(len(analyzed_articles[news]) for news in self.data.keys()),
            "not_analyzed": sum(len(not_analyzed_articles[news]) for news in self.data.keys())
        }

        return return_dict

