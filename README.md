# AI-Powered Content Management System 🚀

An automated, cross-platform content creation and publishing ecosystem. The system scrapes the latest tech trends, validates information via web search, triggers AI generation pipelines for multi-platform media (text, images, video), and orchestrates publishing via a localized markdown-based review queue.

## 🛠️ Key Core Components

### 1. Data Fetchers (`src/fetchers/`)
* **Social & Dev Aggregators:** Pulls hot trends, code repositories, and research papers from Reddit, GitHub, YouTube, and Hugging Face.
* **Search Fetcher:** Runs automated web lookups to verify facts and pull supplementary contextual links before generating media assets.

### 2. Creative Engine (`src/generators/`)
* **Content:** Uses LLMs to shape text posts optimized for target platform limits.
* **Media & Video:** Automates asset synthesis by creating imagery and compiling video variations (`video_editor.py`) for vertical short-form platforms.

### 3. Human-In-The-Loop Review (`src/managers/`)
To protect brand safety, the system implements a local file-based approval system via `review_manager.py`:
* **Draft Export:** Pulls staging content out of Google Sheets and converts them into Markdown files with clean YAML frontmatter blocks inside a local `/reviews` directory.
* **Local Editing:** Developers/Content Managers edit the status property inside the `.md` header from `status: 'Draft'` to `status: 'Approved'`.
* **Sheet Synchronization:** Scanning the files pushes approved items back up to the production deployment queue.

### 4. Direct Publishers (`src/publishers/`)
Handles heavy background API worker distribution across platforms:
* **Text & Images:** Multi-platform routing to X (Twitter) and Meta (Facebook/Instagram).
* **Video Shorts:** Auto-upload schedules mapping straight to TikTok and YouTube Shorts.

---

## ⚙️ Getting Started

### Prerequisites
* Python 3.10+ installed.
* [uv](https://github.com) package manager (Recommended for fast builds).

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com
   cd content-managment-through-ai
   ```

2. **Sync Virtual Environment & Dependencies:**
   Using `uv`:
   ```bash
   uv sync
   ```
   *Alternatively, using standard pip:*
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Environment Variables:**
   ```bash
   cp .env.example .env
   ```
   Open `.env` and fill out your required credentials:
   ```env
   # LLM & Core Configuration
   OPENAI_API_KEY=your_key

   # Data Fetcher Integration API Keys
   REDDIT_CLIENT_ID=your_id
   REDDIT_CLIENT_SECRET=your_secret
   SEARCH_API_KEY=your_key

   # Storage & Database Sheets
   GOOGLE_SHEET_ID=your_sheet_id
   ```

---

## 🚀 Execution & Usage

### Running the System End-to-End
To execute the pipeline (Scrape data $\rightarrow$ Generate posts $\rightarrow$ Update operational schedule):
```bash
python main.py
```

### Reviewing and Approving Content
1. **Generate review documents:**
   ```bash
   python -m src.managers.review_manager
   ```
2. Open the newly generated markdown files inside the generated `/reviews/` directory.
3. Review your drafts. Change `status: 'Draft'` to `status: 'Approved'` within the YAML header.
4. Run the script again to sync changes up to your remote Google Sheet queue for publishing.

### Local Dashboard Interface
To view structural configurations and monitor metrics visually:
```bash
python app.py
```
Then navigate your browser to `http://localhost:5000` (or the configured hosting port) to interact with the frontend files inside `/static`.

---

## 📄 License
This project is licensed under the [MIT License](https://opensource.org).
