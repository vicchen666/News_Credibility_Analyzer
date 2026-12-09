import json

class Output:
    @staticmethod
    def clear_output():
        with open("output/output.txt", "w", encoding="utf-8") as f:
            f.write("")

    @staticmethod
    def output(data):
        with open("output/output.txt", "a", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
    

    