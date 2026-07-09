import requests
import os
from datetime import datetime, timedelta

class GitHubFetcher:
    def __init__(self):
        self.token = os.getenv("GITHUB_TOKEN")
        self.headers = {"Accept": "application/vnd.github.v3+json"}
        if self.token:
            self.headers["Authorization"] = f"token {self.token}"

    def fetch_trending_repos(self, topic="impact ai", days_ago=7, limit=5):
        """
        Fetches trending repositories based on a topic query over the last N days.
        """
        date_threshold = (datetime.utcnow() - timedelta(days=days_ago)).strftime('%Y-%m-%d')
        
        # Build query. Example: "impact ai created:>2023-01-01"
        query = f'"{topic}" created:>{date_threshold}'
        url = f"https://api.github.com/search/repositories?q={requests.utils.quote(query)}&sort=stars&order=desc"
        
        response = requests.get(url, headers=self.headers)
        
        if response.status_code != 200:
            print(f"Error fetching from GitHub: {response.text}")
            return []
            
        data = response.json()
        items = data.get("items", [])[:limit]
        
        results = []
        for item in items:
            results.append({
                "source": "GitHub",
                "title": item.get("name"),
                "description": item.get("description"),
                "url": item.get("html_url"),
                "stars": item.get("stargazers_count"),
                "language": item.get("language")
            })
            
        return results

if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    
    fetcher = GitHubFetcher()
    print("Fetching GitHub...")
    res = fetcher.fetch_trending_repos(topic="impact ai")
    for r in res:
        print(f"{r['title']} - {r['stars']} stars\n{r['url']}\n")
