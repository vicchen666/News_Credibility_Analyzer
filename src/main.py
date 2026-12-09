import os
from dotenv import load_dotenv
from src.log import Log
import src.news_handler as news_handler
from src.analyze import Analyze
from src.output import Output
from src.database import Database
load_dotenv()

gemini_model_list = [
    "gemini-3.8-flash",
    "gemini-4-hydrogen",
    "gemini-3.6-flash",
    ]

def process_news_data():
    Log.clear_log()
    Output.clear_output()
    newsdata_api_key = os.getenv("NEWSDATA_API_KEY")
    gemini_api_key = os.getenv("GEMINI_API_KEY")
    analyze = Analyze(gemini_api_key, model=gemini_model_list[2])
    database = Database()
    categories = ["politics", "crime"]
    analyze_enabled = True  # Set to True to enable analysis, False to disable

    content = news_handler.get_news_data(newsdata_api_key, min_articles=50, analyze=analyze_enabled)
    Log.info(f"Total articles fetched: {sum(len(articles) for articles in content.values())}")
    if sum(len(articles) for articles in content.values()) == 0:
        Log.error("No news from the news API or database.\nProbably the API quota has been reached. Please try again later.")
        return

    if analyze_enabled:
        analyze.analyze_news(content)
    else:
        Log.info("Analysis is disabled. Skipping analysis step.")
        for articles in content.values():
            for article in articles:
                article['analysis'] = None

    Output.output(content)
    database.add_articles(content)

if __name__ == "__main__":
    print("Enter 'help' for usage instructions.")
    while True:
        command = input("").strip().lower()
        if command == "exit":
            break
        elif command == "help":
            print("Available commands:")
            print("  help    - Show this help message.")
            print("  get     - Fetch news articles, analyze them, and save to database.")
            print("  get [-c | --categories] <category1,category2,...> - Fetch news articles for specific categories.")
            print("  get [-n | --no-analyze] - Fetch news articles without analysis.")
            print("  exit    - Exit the program.")
        elif command == "get":
            process_news_data()
        else:
            print(f"Unknown command: {command}. Enter 'help' for usage instructions.")

