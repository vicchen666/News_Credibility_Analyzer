import os
from dotenv import load_dotenv
from src.log import Log
import src.news_handler as news_handler
from src.analyze import Analyze
from src.summary import Summary
from src.database import Database
from src.summary import Summary
load_dotenv()

gemini_model_list = [
    "gemini-3.8-flash",
    "gemini-4-hydrogen",
    "gemini-3.6-flash"
]

categories_list = [
    "top",
    "politics",
    "crime",
    "sports",
    "entertainment",
    "technology",
    "health",
    "business",
    "science"
]

def process_news_data(analyze_enabled=True, category=None, gemini_model=0, summary_enabled=True):
    newsdata_api_key = os.getenv("NEWSDATA_API_KEY")
    gemini_api_key = os.getenv("GEMINI_API_KEY")
    analyze = Analyze(gemini_api_key, model=gemini_model_list[gemini_model])
    database = Database()

    content = news_handler.get_news_data(newsdata_api_key, min_articles=50, analyze=analyze_enabled, tag=category)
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

    if summary_enabled:
        summary = Summary()
        summary.clear_summary()
        summary_results = summary.summarize(content, category=category)
        if category:
            title = f"Summary Results for Category: {category} in The Fetched Articles"
        else:
            title = "Summary Results in The Fetched Articles"

        summary.save_summary(summary_results, title=title)

    database.add_articles(content)

def process_summaries(category=None):
    summary = Summary()
    summary.clear_summary()
    database = Database()
    summary_results = summary.summarize(database.data, category=category)
    if category:
        title = f"Summary Results for Category: {category} in Database"
    else:
        title = "Summary Results in Database"

    summary.save_summary(summary_results, title=title)

if __name__ == "__main__":
    Log.clear_log()

    print("Enter 'help' for usage instructions.")
    while True:
        command = input("> ").strip().lower()
        segments = command.split()

        if command == "exit":
            break
        elif command == "help":
            print("Available commands:")
            print("  help    - Show this help message.")
            print("  get     - Fetch news articles, analyze them, and save to database.")
            print("  get [-c | --category] <category> - Fetch news articles for a specific category.")
            print("  get [-a | --no-analyze] - Fetch news articles without analysis by Gemini.")
            print("  get [-s | --no-summary] - Fetch news articles without generating summaries.")
            print("  get [-g | --gemini-model] <model_number> - Specify which Gemini model to use for analysis.")
            print("  sum     - Generate summaries for articles that have already been analyzed and saved in the database.")
            print("  sum [-c | --category] <category> - Generate summaries for a specific category.")
            print("  gemini  - Show available Gemini models.")
            print("  categories - Show available news categories.")
            print("  clear   - Clear all articles from the database.")
            print("  exit    - Exit the program.")
        elif command.startswith("get"):
            analyze_enabled = True
            category = None
            gemini_model = 0
            summary_enabled = True

            if "-a" in segments or "--no-analyze" in segments:
                analyze_enabled = False
    
            if "-c" in segments or "--category" in segments:
                try:
                    category_index = segments.index("-c") if "-c" in segments else segments.index("--category")
                    category = segments[category_index + 1]
                except (ValueError, IndexError):
                    print("Error: Please provide a category after '-c' or '--category'.")
                    continue

            if "-g" in segments or "--gemini-model" in segments:
                try:
                    gemini_model_index = segments.index("-g") if "-g" in segments else segments.index("--gemini-model")
                    gemini_model = int(segments[gemini_model_index + 1])
                except (ValueError, IndexError):
                    print("Error: Please provide a valid model number after '-g' or '--gemini-model'.")
                    continue

            if "-s" in segments or "--no-summary" in segments:
                summary_enabled = False

            process_news_data(analyze_enabled=analyze_enabled, category=category, gemini_model=gemini_model, summary_enabled=summary_enabled)
            print("News fetching and processing completed.")
        
        elif command.startswith("sum"):
            category = None

            if "-c" in segments or "--category" in segments:
                try:
                    category_index = segments.index("-c") if "-c" in segments else segments.index("--category")
                    category = segments[category_index + 1]
                    if category not in categories_list:
                        print(f"Error: '{category}' is not a valid category. Use 'categories' command to see the list of available categories.")
                        continue
                except (ValueError, IndexError):
                    print("Error: Please provide a category after '-c' or '--category'.")
                    continue

            process_summaries(category=category)
            print("Summary generation completed.")

        elif command == "gemini":
            print("Available Gemini models:")
            for i, model in enumerate(gemini_model_list):
                print(f"  {i}: {model}")

        elif command == "categories":
            print("Available news categories:")
            for category in categories_list:
                print(f"  {category}")

        elif command == "clear":
            database = Database()
            database.clear_all()
            print("Database cleared.")

        else:
            print(f"Unknown command: {command}. Enter 'help' for usage instructions.")

