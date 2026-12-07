# 專案名稱

新聞可信度與標題誇大分析系統（News Credibility Analyzer）

## 專案動機（Project Motivation）

隨著網路媒體興起，許多新聞標題逐漸傾向使用誇張、情緒化或具有點擊誘導性的文字來吸引讀者點閱。然而讀者往往沒有足夠時間閱讀全文並判斷內容是否客觀，容易受到標題影響而產生錯誤認知。因此，本專案希望透過新聞資料蒐集、網頁內容擷取以及生成式 AI 分析，自動評估新聞標題的誇大程度、新聞內容的客觀性與公共價值，協助使用者更有效率地辨識資訊品質，提升媒體識讀能力。

## 專案規劃（Project Plan）

本專案將結合兩個 Web API 與網頁爬蟲技術完成新聞分析流程。首先使用 NewsData.io API 取得台灣主流媒體（如 TVBS、自由時報、公視、民視及東森）的最新新聞標題、摘要與網址。接著利用 Beautiful Soup 擷取新聞網頁中的完整內文、作者與發布資訊，以滿足課程要求的網頁爬蟲功能。之後透過 Gemini API 分析標題是否具有誇大或 Clickbait 傾向，並評估新聞內容的客觀性、資訊完整度及公共價值，同時比較標題與內文的一致性。最後系統將產生分析報告，提供誇大程度評分、客觀性評分及分析說明，協助使用者快速了解新聞品質。

## 使用者互動（User Interaction）

1. 使用者選擇新聞來源。
2. 系統透過 NewsData.io API 取得最新新聞。
3. 使用者選擇欲分析的新聞。
4. 系統爬取完整新聞內容。
5. Gemini API 進行分析。
6. 顯示分析結果與評分報告。

### 輸出內容

- 新聞標題
- 新聞來源
- 標題誇大程度評分
- 客觀性評分
- 公共價值評分
- 標題與內文一致性評分
- AI 分析說明

## 環境需求

### 套件
- pip install requests
- pip install bs4
- pip install dotenv
- pip install google-genai

### API 金鑰
- NewsData.io API 金鑰 (NEWSDATA_API_KEY)
- Gemini API 金鑰 (GEMINI_API_KEY)
