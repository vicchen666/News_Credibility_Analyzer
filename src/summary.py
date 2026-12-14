import os
import json
from src.log import Log
from src.database import Database

class Statistics:
    def __init__(self):
        self.highest = None
        self.lowest = None
        self.highest_url = None
        self.lowest_url = None
        self.sum = 0
        self.count = 0

    def update(self, score, url=None):
        if self.highest is None or score > self.highest:
            self.highest = score
            self.highest_url = url
        if self.lowest is None or score < self.lowest:
            self.lowest = score
            self.lowest_url = url
        self.sum += score
        self.count += 1

    def get_average(self):
        if self.count == 0:
            return 0
        return self.sum / self.count

class Summary:
    @staticmethod
    def clear_summary():
        if not os.path.exists("output"):
            os.makedirs("output")
        with open("output/summary.txt", "w", encoding="utf-8") as f:
            f.write("")

        Log.info("Summary file cleared: output/summary.txt")

    @staticmethod
    def save_summary(summary_results, title="Summary Results"):
        with open("data/data.json", "r", encoding="utf-8") as f:
            news_sources_data = json.load(f).get("news_sources", {})

        with open("output/summary.txt", "a", encoding="utf-8") as f:
            f.write(f"{'='*len(title)}\n")
            f.write(f"{title}\n")
            f.write(f"{'='*len(title)}\n\n")
            for news_source, stats in summary_results.items():
                summary_string = ""
                summary_string += f"News Source: {news_sources_data[news_source]['name']}\n"
                summary_string += f"Total Articles: {stats['total']}\n"
                summary_string += f"Analyzed Articles: {stats['analyzed']}\n"
                summary_string += f"Not Analyzed Articles: {stats['not_analyzed']}\n"
                summary_string += f"Exaggeration Score:\n"
                summary_string += f"  Highest: {stats['exaggeration_score'].highest} - {stats['exaggeration_score'].highest_url}\n"
                summary_string += f"  Lowest: {stats['exaggeration_score'].lowest} - {stats['exaggeration_score'].lowest_url}\n"
                summary_string += f"  Average: {stats['exaggeration_score'].get_average()}\n"
                summary_string += f"Objectivity Score:\n"
                summary_string += f"  Highest: {stats['objectivity_score'].highest} - {stats['objectivity_score'].highest_url}\n"
                summary_string += f"  Lowest: {stats['objectivity_score'].lowest} - {stats['objectivity_score'].lowest_url}\n"
                summary_string += f"  Average: {stats['objectivity_score'].get_average()}\n"
                summary_string += f"Evidence Score:\n"
                summary_string += f"  Highest: {stats['evidence_score'].highest} - {stats['evidence_score'].highest_url}\n"
                summary_string += f"  Lowest: {stats['evidence_score'].lowest} - {stats['evidence_score'].lowest_url}\n"
                summary_string += f"  Average: {stats['evidence_score'].get_average()}\n"
                summary_string += f"Public Value Score:\n"
                summary_string += f"  Highest: {stats['public_value_score'].highest} - {stats['public_value_score'].highest_url}\n"
                summary_string += f"  Lowest: {stats['public_value_score'].lowest} - {stats['public_value_score'].lowest_url}\n"
                summary_string += f"  Average: {stats['public_value_score'].get_average()}\n"
                summary_string += f"Consistency Score:\n"
                summary_string += f"  Highest: {stats['consistency_score'].highest} - {stats['consistency_score'].highest_url}\n"
                summary_string += f"  Lowest: {stats['consistency_score'].lowest} - {stats['consistency_score'].lowest_url}\n"
                summary_string += f"  Average: {stats['consistency_score'].get_average()}\n"
                summary_string += f"Political Scores:\n"
                for key, stat in stats["politics"].items():
                    summary_string += f"  {key.capitalize()}:\n"
                    summary_string += f"    Highest: {stat.highest} - {stat.highest_url}\n"
                    summary_string += f"    Lowest: {stat.lowest} - {stat.lowest_url}\n"
                    summary_string += f"    Average: {stat.get_average()}\n"
                f.write(summary_string)
                f.write("\n")

        Log.info(f"Summary results saved to output/summary.txt with title: {title}")

    @staticmethod
    def summarize(data, category=None):
        summary_results = {}
        for news_source, articles in data.items():
            summary_results[news_source] = {
                "total": 0,
                "analyzed": 0,
                "not_analyzed": 0,
                "exaggeration_score": Statistics(),
                "objectivity_score": Statistics(),
                "evidence_score": Statistics(),
                "public_value_score": Statistics(),
                "consistency_score": Statistics(),
                "politics": {
                    "relevance": Statistics(),
                    "kmt": Statistics(),
                    "dpp": Statistics(),
                    "tpp": Statistics(),
                }
            }
            for article in articles:
                if category is not None and category not in article.get('categories', ''):
                    if category == "politics":
                        if article.get('analysis') is None:
                            continue
                        if article['analysis'].get('politics').get('relevance') < 50:
                            continue
                    else:
                        continue

                summary_results[news_source]["total"] += 1
                if article.get('analysis') is None:
                    summary_results[news_source]["not_analyzed"] += 1
                else:
                    summary_results[news_source]["analyzed"] += 1
                    for key in summary_results[news_source].keys():
                        if key in article['analysis']:
                            if key == "politics":
                                for sub_key in summary_results[news_source][key].keys():
                                    score = article['analysis'][key][sub_key]
                                    summary_results[news_source][key][sub_key].update(score, url=article['url'])
                            else:
                                score = article['analysis'][key]
                                summary_results[news_source][key].update(score, url=article['url'])

        Log.info(f"Summary results generated for {len(summary_results)} news sources.")
        return summary_results
    
    @staticmethod
    def process_summaries(category=None):
        Summary.clear_summary()
        database = Database()
        summary_results = Summary.summarize(database.data, category=category)
        if category:
            title = f"Summary Results for Category: {category} in Database"
        else:
            title = "Summary Results in Database"

        Summary.save_summary(summary_results, title=title)