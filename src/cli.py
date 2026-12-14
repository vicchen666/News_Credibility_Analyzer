import json
from src.database import Database
import src.news_handler as news_handler
from src.summary import Summary
from src.log import Log

class CLI:
    def __init__(self):
        with open("data/data.json", "r", encoding="utf-8") as f:
            data = json.load(f)
            self.model_list = data.get("models", [])
            self.categories_list = data.get("news_categories", [])
            self.news_sources_list = data.get("news_sources", {}).keys()
    
    def run(self, newsdata_api_key=None, gemini_api_key=None):
        Log.output("Welcome to the News Credibility Analyzer!")
        Log.output("Type 'help' for usage instructions.")

        self.newsdata_api_key = newsdata_api_key
        self.gemini_api_key = gemini_api_key
        while True:
            command = input("> ").strip()
            Log.input(f"User command: {command}")
            segments = command.split()
            if not segments:
                continue

            if command == "exit":
                self.exit()
                break
            elif command == "help":
                self.help()
            elif command.startswith("get"):
                self.get(segments)
            elif command.startswith("sum"):
                self.summarize(segments)
            elif command.startswith("info"):
                self.info(segments)
            elif command.startswith("data"):
                self.data(segments)
            else:
                self.unknown_command(command)

    def exit(self):
        Log.output("Exiting the program.")

    def help(self):
        Log.output("Available commands:")
        Log.output("  help    - Show this help message.")
        Log.output("  get     - Fetch news articles, analyze them, and save to database.")
        Log.output("  get [-c | --category] <category> - Fetch news articles for a specific category.")
        Log.output("  get [-a | --no-analyze] - Fetch news articles without analysis by Gemini.")
        Log.output("  get [-s | --no-summary] - Fetch news articles without generating summaries.")
        Log.output("  get [-m | --model] <model_number> <retry_times> <retry_delay> - Specify which Model to use for analysis, and the number of times to retry and the delay between retries. (default is 0, which is gemini-3.8-flash, and 0 retries, 0 delay).")
        Log.output("  get [-r | --min-articles] <number> - Specify the minimum number of articles to fetch (default is 50).")
        Log.output("  get [-n | --news] <news_source1>,<news_source2>,... - Specify the news source to fetch articles from. (default is all sources).")
        Log.output("  sum     - Generate summaries for articles that have already been analyzed and saved in the database.")
        Log.output("  sum [-c | --category] <category> - Generate summaries for a specific category.")
        Log.output("  info news - Show available news sources.")
        Log.output("  info models - Show available AI models.")
        Log.output("  info categories - Show available news categories.")
        Log.output("  data    - Show database information.")
        Log.output("  data clear   - Clear all articles from the database.")
        Log.output("  data clear [-n | --news] <news_source1>,<news_source2>,... - Clear articles from specific news sources in the database.")
        Log.output("  data clear [-m | --model] <model1>,<model2>,... - Clear articles analyzed by specific models in the database.")
        Log.output("  data clear [-a | --analysis-only] - Clear only the analysis results from the database, keeping the articles themselves.")
        Log.output("  exit    - Exit the program.")

    def get(self, segments):
        analyze_enabled = True
        category = None
        model = self.model_list[0]  # Default to the first model
        retry_times = 0  # Default to 0 retries
        retry_delay = 0  # Default to 0 seconds delay
        min_articles = 50
        summary_enabled = True
        news_sources = self.news_sources_list  # Default to all news sources
        if "-a" in segments or "--no-analyze" in segments:
            analyze_enabled = False

        if "-c" in segments or "--category" in segments:
            try:
                category_index = segments.index("-c") if "-c" in segments else segments.index("--category")
                category = segments[category_index + 1]

                if category not in self.categories_list:
                    Log.error(f"'{category}' is not a valid category. Use 'categories' command to see the list of available categories.")
                    return

            except (ValueError, IndexError):
                Log.error("Please provide a category after '-c' or '--category'.")
                return

        if "-m" in segments or "--model" in segments:
            gemini_model_index = segments.index("-m") if "-m" in segments else segments.index("--model")

            try:
                model = self.model_list[int(segments[gemini_model_index + 1])]
            except (ValueError, IndexError):
                Log.error("Please provide a valid model number after '-m' or '--model'.")
                return

            try:
                retry_times = int(segments[gemini_model_index + 2])
                if retry_times < 0:
                    Log.error("Retry times must be a non-negative integer.")
                    return

                retry_delay = int(segments[gemini_model_index + 3])
                if retry_delay < 0:
                    Log.error("Retry delay must be a non-negative integer.")
                    return

            except:
                pass  # If retry_times or retry_delay are not provided, defaults will be used (0 retries, 0 delay)

        if "-s" in segments or "--no-summary" in segments:
            summary_enabled = False

        if "-r" in segments or "--min-articles" in segments:
            try:
                min_articles_index = segments.index("-r") if "-r" in segments else segments.index("--min-articles")
                min_articles = int(segments[min_articles_index + 1])
            except (ValueError, IndexError):
                Log.error("Please provide a valid number after '-r' or '--min-articles'.")
                return

        if "-n" in segments or "--news" in segments:
            try:
                news_sources_index = segments.index("-n") if "-n" in segments else segments.index("--news")
                news_sources = segments[news_sources_index + 1].split(",")

                if not all(news_source in self.news_sources_list for news_source in news_sources):
                    Log.error("One or more specified news sources are invalid.")
                    return

            except (ValueError, IndexError):
                Log.error("Please provide a valid news source after '-n' or '--news'.")
                return

        news_handler.process_news_data(
            analyze_enabled=analyze_enabled,
            category=category,
            model=model,
            retry_times=retry_times,
            retry_delay=retry_delay,
            summary_enabled=summary_enabled,
            min_articles=min_articles,
            news_sources=news_sources,
            newsdata_api_key=self.newsdata_api_key,
            gemini_api_key=self.gemini_api_key
        )
        Log.output("News fetching and processing completed.")
    
    def summarize(self, segments):
        category = None

        if "-c" in segments or "--category" in segments:
            try:
                category_index = segments.index("-c") if "-c" in segments else segments.index("--category")
                category = segments[category_index + 1]

                if category not in self.categories_list:
                    Log.error(f"'{category}' is not a valid category. Use 'categories' command to see the list of available categories.")
                    return

            except (ValueError, IndexError):
                Log.error("Please provide a category after '-c' or '--category'.")
                return

        Summary.process_summaries(category=category)
        Log.output("Summary generation completed.")

    def info(self, segments):
        if len(segments) < 2:
            Log.error("Please specify what information you want.")
            return

        if segments[1] == "news":
            Log.output("Available news sources:")
            output = "  "
            for news_source in self.news_sources_list:
                output += f"{news_source}, "
            Log.output(output[:-2])  # Remove the last comma and space
        elif segments[1] == "models":
            Log.output("Available AI models:")
            for i, model in enumerate(self.model_list):
                Log.output(f"  {i}: {model}")
        elif segments[1] == "categories":
            output = "  "
            Log.output("Available news categories:")
            for category in self.categories_list:
                output += f"{category}, "
            Log.output(output[:-2])  # Remove the last comma and space
        else:
            Log.error("Invalid information type.")
    
    def data(self, segments):
        if len(segments) == 1:
            self.data_status(segments)
        elif segments[1] == "clear":
            self.data_clear(segments[1:])

    def data_status(self, segments):
        database = Database()
        database_article_stats = database.get_num_articles()

        for news_source, stats in database_article_stats.items():
            Log.output(f"  {news_source}: {stats['total']} articles")
            Log.output(f"    Analyzed: {stats['analyzed']}")
            Log.output(f"    Not analyzed: {stats['not_analyzed']}")

        database_model_stats = database.get_num_models()
        if database_model_stats:
            Log.output("\n  AI Models:")
            for model, count in database_model_stats.items():
                Log.output(f"    {model}: {count} articles")

    def data_clear(self, segments):
        database = Database()
        news_sources = self.news_sources_list  # Default to all news sources``
        models = None
        clear_analysis_only = False

        if "-a" in segments or "--analysis-only" in segments:
            clear_analysis_only = True

        if "-n" in segments or "--news" in segments:
            try:
                news_sources_index = segments.index("-n") if "-n" in segments else segments.index("--news")
                news_sources = segments[news_sources_index + 1].split(",")
        
                if not all(news_source in self.news_sources_list for news_source in news_sources):
                    Log.error("One or more specified news sources are invalid.")
                    return

            except (ValueError, IndexError):
                Log.error("Please provide a valid news source after '-n' or '--news'.")
                return

        if "-m" in segments or "--model" in segments:
            try:
                models_index = segments.index("-m") if "-m" in segments else segments.index("--model")
                models = segments[models_index + 1].split(",")
                models = [self.model_list[int(model)] for model in models]  # Convert model numbers to model names

            except (ValueError, IndexError):
                Log.error("Please provide a valid model number after '-m' or '--model'.")
                return

        Log.output(f"Criteria for clearing articles:")
        Log.output(f"  News sources: {', '.join(news_sources)}")
        if models:
            Log.output(f"  Models: {', '.join(models)}")
        if clear_analysis_only:
            Log.output(f"  Clear analysis only: Yes")
        if not self.yes_or_no(f"Are you sure you want to clear articles matching all specified criteria? This action cannot be undone."):
            Log.output("Clear operation cancelled.")
            return

        # Only clear the articles that match all the specified criteria, or clear all if none specified
        database.clear(news_sources=news_sources, models=models, clear_analysis_only=clear_analysis_only)
        if clear_analysis_only:
            Log.output(f"Cleared analysis results.")
        else:
            Log.output(f"Cleared articles from the database.")

    def yes_or_no(self, prompt):
        while True:
            answer = input(prompt + " (y/N): ").strip().lower()
            if answer in ['y', 'yes']:
                return True
            elif answer in ['n', 'no']:
                return False
            else:
                return False
    
    def unknown_command(self, command):
        Log.error(f"Unknown command: {command}. Enter 'help' for usage instructions.")
    