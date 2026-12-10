import os
from dotenv import load_dotenv
from src.log import Log
from src.cli import CLI

if __name__ == "__main__":
    Log.clear_log()
    load_dotenv()
    newsdata_api_key = os.getenv("NEWSDATA_API_KEY")
    gemini_api_key = os.getenv("GEMINI_API_KEY")

    cli = CLI()
    cli.run(newsdata_api_key=newsdata_api_key, gemini_api_key=gemini_api_key)
