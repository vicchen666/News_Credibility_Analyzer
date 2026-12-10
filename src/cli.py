from src.database import Database
import src.news_handler as news_handler
from src.summary import Summary
from src.log import Log

class CLI:
    def __init__(self):
        self.gemini_model_list = [
            "gemini-3.8-flash",
            "gemini-4-hydrogen",
            "gemini-3.6-flash"
        ]

        self.categories_list = [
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

        self.news_list = [
            "tvbs",
            "ltn",
            "pts",
            "ftv",
            "ebc"
        ]
    
    def run(self, newsdata_api_key=None, gemini_api_key=None):
        Log.output("Welcome to the News Credibility Analyzer!")
        Log.output("Type 'help' for usage instructions.")

        self.newsdata_api_key = newsdata_api_key
        self.gemini_api_key = gemini_api_key
        while True:
            command = input("> ").strip()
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
        Log.output("Exiting the program. Goodbye!")

    def help(self):
        Log.output("Available commands:")
        Log.output("  help    - Show this help message.")
        Log.output("  get     - Fetch news articles, analyze them, and save to database.")
        Log.output("  get [-c | --category] <category> - Fetch news articles for a specific category.")
        Log.output("  get [-a | --no-analyze] - Fetch news articles without analysis by Gemini.")
        Log.output("  get [-s | --no-summary] - Fetch news articles without generating summaries.")
        Log.output("  get [-m | --model] <model_number> - Specify which Model to use for analysis. (default is 0, which is gemini-3.8-flash).")
        Log.output("  get [-r | --min-articles] <number> - Specify the minimum number of articles to fetch (default is 50).")
        Log.output("  get [-n | --news] <news_source1>,<news_source2>,... - Specify the news source to fetch articles from. (default is all sources).")
        Log.output("  sum     - Generate summaries for articles that have already been analyzed and saved in the database.")
        Log.output("  sum [-c | --category] <category> - Generate summaries for a specific category.")
        Log.output("  info news - Show available news sources.")
        Log.output("  info gemini - Show available Gemini models.")
        Log.output("  info categories - Show available news categories.")
        Log.output("  data    - Show database information.")
        Log.output("  data clear   - Clear all articles from the database.")
        Log.output("  data clear [-n | --news] <news_source1>,<news_source2>,... - Clear articles from specific news sources in the database.")
        Log.output("  exit    - Exit the program.")

    def get(self, segments):
        analyze_enabled = True
        category = None
        gemini_model = self.gemini_model_list[0]  # Default to the first model
        min_articles = 50
        summary_enabled = True
        news_sources = self.news_list  # Default to all news sources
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
            try:
                gemini_model_index = segments.index("-m") if "-m" in segments else segments.index("--model")
                gemini_model = self.gemini_model_list[int(segments[gemini_model_index + 1])]
                
            except (ValueError, IndexError):
                Log.error("Please provide a valid model number after '-m' or '--model'.")
                return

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

                if not all(source in self.news_list for source in news_sources):
                    Log.error("One or more specified news sources are invalid.")
                    return

            except (ValueError, IndexError):
                Log.error("Please provide a valid news source after '-n' or '--news'.")
                return

        news_handler.process_news_data(
            analyze_enabled=analyze_enabled,
            category=category, gemini_model=gemini_model,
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
            for news in self.news_list:
                Log.output(f"  {news}")
        elif segments[1] == "gemini":
            Log.output("Available Gemini models:")
            for i, model in enumerate(self.gemini_model_list):
                Log.output(f"  {i}: {model}")
        elif segments[1] == "categories":
            Log.output("Available news categories:")
            for category in self.categories_list:
                Log.output(f"  {category}")
        else:
            Log.error("Invalid information type.")
    
    def data(self, segments):
        if len(segments) == 1:
            self.data_status(segments)
        elif segments[1] == "clear":
            self.data_clear(segments[1:])

    def data_status(self, segments):
        database = Database()
        database_stats = database.get_num_articles()

        for news, stats in database_stats.items():
            Log.output(f"  {news}: {stats['total']} articles")
            Log.output(f"    Analyzed: {stats['analyzed']}")
            Log.output(f"    Not analyzed: {stats['not_analyzed']}")


    def data_clear(self, segments):
        database = Database()

        if "-n" in segments or "--news" in segments:
            try:
                news_sources_index = segments.index("-n") if "-n" in segments else segments.index("--news")
                news_sources = segments[news_sources_index + 1].split(",")
        
                if not all(source in self.news_list for source in news_sources):
                    Log.error("One or more specified news sources are invalid.")
                    return
                
                if not self.yes_or_no(f"Are you sure you want to clear articles from the following news sources: {', '.join(news_sources)}?"):
                    Log.output("Clear operation cancelled.")
                    return

                database.clear(news_sources=news_sources)
                Log.output(f"Cleared articles from news sources: {', '.join(news_sources)}")

            except (ValueError, IndexError):
                Log.error("Please provide a valid news source after '-n' or '--news'.")
                return
        else:
            if not self.yes_or_no("Are you sure you want to clear all articles?"):
                Log.output("Clear operation cancelled.")
                return

            database.clear_all()
            Log.output("Cleared all articles from the database.")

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
    