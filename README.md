# 新聞可信度分析器

以 Python 建置的命令列工具，會透過 NewsData.io 取得新聞資料、擷取新聞網頁內文，再使用 Google Gemini 評估新聞內容。文章與分析結果會存入本機 JSON 資料庫，並可產生摘要報告。

## 功能

- 從 NewsData.io 擷取新聞標題、連結、日期、作者及分類。
- 使用 Beautiful Soup 擷取新聞網站內文；目前設定的來源為 TVBS、自由時報、公視、民視、東森新聞及三立新聞。
- 使用 Gemini 評估新聞誇大程度、客觀性、證據充分度、公共價值、標題與內文一致性，以及政治相關程度與政黨傾向。
- 將文章與分析結果儲存於 `data/database.json`，並彙整分數與文章數量至 `output/summary.txt`。
- 透過命令列查詢資料庫、指定新聞來源及分類，或重新產生摘要。

AI 評分是依據文章內容產生的參考結果，不能取代查證或專業判斷。請自行核對原始新聞與引用資料。

## 環境需求

- Python 3
- NewsData.io API 金鑰（可使用免費方案，每天有 200 Credits 可用，約可抓取 2000 篇新聞）
- Google Gemini API 金鑰（可使用免費方案，因為每個模型每天的請求次數有限，請妥善管理使用次數，若超過限制，可切換至其他模型）

## 安裝與設定

請在專案根目錄執行以下指令建立虛擬環境並安裝套件：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install requests beautifulsoup4 python-dotenv google-genai pydantic
```

使用 macOS 或 Linux 時，啟用虛擬環境的指令為：

```bash
source .venv/bin/activate
```

在專案根目錄建立 `.env` 檔案，填入自己的 API 金鑰：

```dotenv
NEWSDATA_API_KEY=你的_NewsData.io_API_金鑰
GEMINI_API_KEY=你的_Gemini_API_金鑰
```

請勿將 `.env` 或 API 金鑰提交至版本控制。程式啟動時會透過 `python-dotenv` 載入這兩個環境變數。

## 啟動程式

在專案根目錄執行：

```bash
python -m src.main
```

啟動後會進入互動式命令列；輸入 `help` 可查看指令，輸入 `exit` 離開。

## 命令列指令

### 查詢可用項目

```text
info news        列出新聞來源
info models      列出 Gemini 模型及索引
info categories  列出新聞分類
```

例如，執行 `info models` 可以取得模型索引；索引為 `0` 時代表設定檔中的第一個模型。

### 擷取及分析新聞

```text
get
get -n tvbs,pts
get -c politics
get -r 20
get -m 0 2 5
get -a
get -s
```

`get` 預設會使用設定檔中的所有新聞來源，以每個來源 50 篇為目標，並執行 Gemini 分析及產生摘要。實際取得數量會受 API 回傳資料、資料庫中可用文章及網站內容影響。

| 選項 | 說明 |
| --- | --- |
| `-n`、`--news` | 指定來源，以逗號分隔，例如 `-n tvbs,pts`。省略時使用所有設定來源。 |
| `-c`、`--category` | 指定新聞分類，例如 `-c politics`。 |
| `-r`、`--min-articles` | 設定每個來源的目標文章數，預設為 50。 |
| `-m`、`--model` | 選擇模型索引；可接續指定重試次數與重試間隔秒數，例如 `-m 0 2 5`。未指定時使用設定檔中的第一個模型，重試次數與間隔皆為 0。 |
| `-a`、`--no-analyze` | 不呼叫 Gemini 分析；文章仍會儲存，並標記為未分析。 |
| `-s`、`--no-summary` | 不產生本次摘要報告。 |

選項可以組合使用，例如 `get -n tvbs,pts -c politics -r 20 -m 1 2 5 -s`。

### 重新產生摘要

```text
sum
sum -c health
```

摘要會根據資料庫中已儲存的文章及分析結果產生，不會重新擷取新聞或執行 Gemini 分析。

### 查詢及清除資料

```text
data
data clear
data clear -n tvbs,pts
data clear -m 0,1
data clear -a
data clear -n tvbs -m 0 -a
```

- `data` 顯示各來源及總計的文章數、已分析數與未分析數，以及每個模型的使用情況。
- `data clear` 清除所有文章。
- `data clear -n`、`--news` 清除指定來源的文章。清除前會要求確認；此提示使用 `(y/N)`，直接按 Enter 會取消操作。
- `data clear -m`、`--model` 清除由指定模型索引分析的文章，索引以逗號分隔，例如 `-m 0,1`。
- `data clear -a`、`--analysis-only` 只清除符合條件的分析結果，保留文章本身。
- `-n`、`-m` 與 `-a` 可以組合使用；未指定來源時會套用所有已設定的來源。

## 專案資料

- `data/data.json`：新聞來源、分類及模型設定。新增新聞來源時，也需在 `src/news_handler.py` 實作對應的網頁內容擷取處理器。
- `data/analysis_standard.txt`：提供給 Gemini 的分析與評分準則。
- `data/database.json`：本機文章與分析結果資料庫。
- `output/log.txt`：程式執行記錄。
- `output/summary.txt`：摘要與評分統計報告。

使用 NewsData.io 與 Gemini 需要網路連線；API 配額或新聞網站頁面結構變更，可能影響文章擷取及分析結果。
