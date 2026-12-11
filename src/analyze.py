import time
from google import genai
from pydantic import BaseModel
from src.log import Log


class ArticleResult(BaseModel):
    id: int
    exaggeration_score: int
    objectivity_score: int
    evidence_score: int
    public_value_score: int
    consistency_score: int
    reason: str

    political_relevance_score: int
    kmt_sentiment: int
    dpp_sentiment: int
    tpp_sentiment: int
    political_reason: str


class AnalysisResult(BaseModel):
    results: list[ArticleResult]

class Analyze:
    def __init__(self, api_key, model="gemini-3.8-flash"):
        self.api_key = api_key
        self.articles = []
        self.client = genai.Client(api_key=self.api_key)
        self.model = model

    def clear(self):
        self.articles = []

    def add_article(self, article):
        self.articles.append(article)

    def analyze_news_api(self, retry_times=0, retry_delay=0):
        Log.output(f"Analyzing {len(self.articles)} articles using {self.model} model...")
        with open("data/analysis_standard.txt", "r", encoding="utf-8") as f:
            analysis_standard = f.read()
        prompt = analysis_standard + "\n\n"

        i = 0
        for article in self.articles:
            content = article.get('text', '')
            if len(content) > 1000:
                Log.warning(f"Article content exceeds 1000 characters. Truncating for analysis. Article title: {article['title']}")
                content = content[:1000]  # Truncate to first 1000 characters
                content += " ... [Content truncated for analysis]"
            prompt += f"id {i}\n"
            prompt += f"title: {article['title']}\n"
            prompt += f"content: {content}\n"
            i += 1

        analysis_result = self.request_analysis(prompt, retry_times=retry_times, retry_delay=retry_delay)
        Log.debug(f"Analysis result: {analysis_result}")

        if analysis_result is None:
            for article in self.articles:
                article['analysis'] = None
        else:
            for result in analysis_result.results:
                self.articles[result.id]['analysis'] = {
                    "analysis_model": self.model,
                    "exaggeration_score": result.exaggeration_score,
                    "objectivity_score": result.objectivity_score,
                    "evidence_score": result.evidence_score,
                    "public_value_score": result.public_value_score,
                    "consistency_score": result.consistency_score,
                    "reason": result.reason,
                    "politics": {
                        "relevance": result.political_relevance_score,
                        "kmt": result.kmt_sentiment,
                        "dpp": result.dpp_sentiment,
                        "tpp": result.tpp_sentiment,
                        "reason": result.political_reason
                    }
                }

    def request_analysis(self, prompt, retry_times=0, retry_delay=0):
        Log.output(f"Sending analysis request to {self.model} using Gemini API...")
        # Log.debug(f"List of available models: {[model.name for model in self.client.models.list()]}")

        config = genai.types.GenerateContentConfig(
            temperature=0,
            # max_output_tokens=2048,
            response_mime_type="application/json",
            response_schema=AnalysisResult
        )
        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=config
            )

        except Exception as e:
            Log.error(f"Error during analysis request: {e}.")
            if retry_times > 0:
                Log.info(f"Retrying analysis request ({retry_times} retries left, waiting {retry_delay} seconds)...")
                time.sleep(retry_delay)
                return self.request_analysis(prompt, retry_times=retry_times - 1, retry_delay=retry_delay)
            return None

        # Log.debug(f"Raw response: {response}")

        return response.parsed

    def analyze_news(self, content, retry_times=0, retry_delay=0):
        for articles in content.values():
            for article in articles:
                self.add_article(article)

        self.analyze_news_api(retry_times=retry_times, retry_delay=retry_delay)
