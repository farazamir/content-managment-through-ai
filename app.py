from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import os
from dotenv import load_dotenv

# Load Env Vars
load_dotenv()

from src.fetchers.github_fetcher import GitHubFetcher
from src.fetchers.reddit_fetcher import RedditFetcher
from src.fetchers.huggingface_fetcher import HuggingFaceFetcher
from src.fetchers.search_fetcher import SearchFetcher
from src.generators.content_generator import ContentGenerator
from src.publishers.meta_publisher import MetaPublisher
from src.publishers.x_publisher import XPublisher

app = FastAPI()

# Mount the static directory
app.mount("/static", StaticFiles(directory="static"), name="static")

# Models
class DraftRequest(BaseModel):
    topic: str
    sources: list[str]

class PublishRequest(BaseModel):
    content: str
    platforms: list[str]

@app.get("/", response_class=HTMLResponse)
async def read_index():
    with open("static/index.html", "r") as f:
        return f.read()

@app.post("/api/draft")
async def generate_draft(request: DraftRequest):
    print(f"Fetching data for topic: '{request.topic}' from {request.sources}...")
    raw_data = ""
    
    # GitHub
    if "github" in request.sources:
        gh = GitHubFetcher()
        gh_data = gh.fetch_trending_repos(topic=request.topic, limit=2)
        if gh_data:
            raw_data += f"\nGitHub Trending:\n{gh_data}"
            
    # Reddit
    if "reddit" in request.sources:
        rd = RedditFetcher()
        rd_data = rd.fetch_top_posts(topic=request.topic, limit=2)
        if rd_data:
            raw_data += f"\nReddit Top Posts:\n{rd_data}"
            
    # HuggingFace
    if "huggingface" in request.sources:
        hf = HuggingFaceFetcher()
        hf_data = hf.fetch_trending_papers(limit=2)
        if hf_data:
            raw_data += f"\nHuggingFace Daily:\n{hf_data}"
            
    # Search
    if "search" in request.sources:
        sr = SearchFetcher()
        sr_data = sr.fetch_news(topic=request.topic, limit=2)
        if sr_data:
            raw_data += f"\nWeb Search:\n{sr_data}"
            
    if not raw_data:
        return {"success": False, "message": "No data found for this topic from the selected sources."}
        
    print("Generating AI Content...")
    content_gen = ContentGenerator()
    
    # We generate a generic post that the user will edit in the UI
    draft_content = content_gen.generate_post(raw_data, platform="Social Media")
    
    return {"success": True, "draft": draft_content, "raw_data": raw_data}

@app.post("/api/publish")
async def publish_content(request: PublishRequest):
    results = {}
    
    if "facebook" in request.platforms:
        meta = MetaPublisher()
        success = meta.publish_to_facebook(request.content)
        results["facebook"] = "Success" if success else "Failed"
        
    if "x" in request.platforms:
        x = XPublisher()
        success = x.publish_tweet(request.content)
        results["x"] = "Success" if success else "Failed"
        
    return {"success": True, "results": results}
