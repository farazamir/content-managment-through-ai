import requests
from bs4 import BeautifulSoup

class SearchFetcher:
    def __init__(self):
        # We use a user agent to mimic a browser
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:109.0) Gecko/20100101 Firefox/112.0"
        }

    def fetch_news(self, topic="impact ai", limit=5):
        """
        Uses DuckDuckGo HTML search to find recent articles.
        """
        results = []
        try:
            url = "https://html.duckduckgo.com/html/"
            data = {"q": topic}
            
            response = requests.post(url, headers=self.headers, data=data)
            
            if response.status_code != 200:
                print(f"Error fetching search results: HTTP {response.status_code}")
                return results
                
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # DuckDuckGo HTML result items
            items = soup.select(".result__body")
            
            for item in items:
                title_elem = item.select_one(".result__title .result__a")
                snippet_elem = item.select_one(".result__snippet")
                
                if title_elem and snippet_elem:
                    title = title_elem.text.strip()
                    url = title_elem.get("href", "")
                    # DuckDuckGo wraps links sometimes
                    if url.startswith("//duckduckgo.com/l/?uddg="):
                        from urllib.parse import unquote
                        url = unquote(url.split("uddg=")[1].split("&")[0])
                        
                    results.append({
                        "source": "Web Search (DDG)",
                        "title": title,
                        "description": snippet_elem.text.strip(),
                        "url": url
                    })
                    
                if len(results) >= limit:
                    break
        except Exception as e:
            print(f"Exception during web search: {e}")
            
        return results

if __name__ == "__main__":
    fetcher = SearchFetcher()
    res = fetcher.fetch_news(topic="latest AI models release")
    for r in res:
        print(f"[{r['source']}] {r['title']}\n{r['url']}\n{r['description']}\n")
