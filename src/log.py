import os
import time

class Log:
    @staticmethod
    def clear_log():
        if not os.path.exists("output"):
            os.makedirs("output")
        with open("output/log.txt", "w", encoding="utf-8") as log_file:
            log_file.write("")

    @staticmethod
    def input(message):
        Log.write_log(message, level="INPUT")
        
    @staticmethod
    def output(message, level="OUTPUT"):
        Log.write_log(message, level=level)
        print(f"{message}")

    @staticmethod
    def info(message):
        Log.write_log(message, level="INFO")
        # print(f"INFO: {message}")

    @staticmethod
    def warning(message):
        Log.write_log(message, level="WARNING")
        print(f"WARNING: {message}")

    @staticmethod
    def error(message):
        Log.write_log(message, level="ERROR")
        print(f"ERROR: {message}")

    @staticmethod
    def debug(message):
        Log.write_log(message, level="DEBUG")
        # print(f"DEBUG: {message}")

    @staticmethod
    def write_log(message, level="INFO"):
        with open("output/log.txt", "a", encoding="utf-8") as log_file:
            log_file.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {level}: {message}\n")
