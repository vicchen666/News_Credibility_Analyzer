import json
import os
from src.log import Log

class Database:
    def __init__(self):
        path = "data/database.json"
        if not os.path.exists(path):
            with open(path, "w", encoding="utf-8") as f:
                json.dump({}, f, ensure_ascii=False, indent=4)

        with open(path, "r", encoding="utf-8") as f:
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

    def clear(self, news_sources=None, models=None, clear_analysis_only=False):
        num_articles = 0

        for news_source in news_sources:
            num_sourced_articles = 0

            if news_source in self.data:
                if clear_analysis_only:
                    for article in self.data[news_source]:
                        if article.get('analysis') is not None:
                            if models:
                                if article['analysis'].get('analysis_model') in models:
                                    article['analysis'] = None
                                    num_sourced_articles += 1
                            else:
                                article['analysis'] = None
                                num_sourced_articles += 1
                else:
                    if models:
                        result_articles = self.data[news_source][:]
                        for article in self.data[news_source]:
                            if article.get('analysis') is not None and article['analysis'].get('analysis_model') in models:
                                result_articles.remove(article)
                                num_sourced_articles += 1

                        self.data[news_source] = result_articles
                    else:
                        num_sourced_articles += len(self.data[news_source])
                        del self.data[news_source]

                Log.info(f"Cleared {num_sourced_articles} articles from news source: {news_source}.")
                num_articles += num_sourced_articles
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
        for news_source, articles in content.items():
            for article in articles:
                self.add_article(news_source, article)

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

        for news_source, articles in self.data.items():
            analyzed_articles[news_source] = []
            not_analyzed_articles[news_source] = []
            for article in articles:
                if article.get('analysis') is None:
                    not_analyzed_articles[news_source].append(article)
                else:
                    analyzed_articles[news_source].append(article)

        return_dict = {}
        for news_source in self.data.keys():
            return_dict[news_source] = {
                "total": len(analyzed_articles[news_source]) + len(not_analyzed_articles[news_source]),
                "analyzed": len(analyzed_articles[news_source]),
                "not_analyzed": len(not_analyzed_articles[news_source])
            }

        return_dict['total'] = {
            "total": sum(len(articles) for articles in self.data.values()),
            "analyzed": sum(len(analyzed_articles[news_source]) for news_source in self.data.keys()),
            "not_analyzed": sum(len(not_analyzed_articles[news_source]) for news_source in self.data.keys())
        }

        return return_dict

    def get_num_models(self):
        model_counts = {}
        for news_source, articles in self.data.items():
            for article in articles:
                if article.get('analysis') is not None:
                    model = article['analysis'].get('analysis_model', 'Unknown')
                    if model not in model_counts:
                        model_counts[model] = 0
                    model_counts[model] += 1

        return model_counts
