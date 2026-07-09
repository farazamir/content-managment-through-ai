import requests
from bs4 import BeautifulSoup

class HuggingFaceFetcher:
    def __init__(self):
        self.base_url = "https://huggingface.co"

    def fetch_trending_papers(self, limit=5):
        """
        Fetches trending daily papers from Hugging Face.
        """
        results = []
        try:
            url = f"{self.base_url}/papers"
            response = requests.get(url)
            
            if response.status_code != 200:
                print(f"Error fetching Hugging Face papers: HTTP {response.status_code}")
                return results
                
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Find paper links (this relies on HF's current DOM structure)
            # Papers usually have an <a> tag pointing to /papers/date/...
            paper_elements = soup.select("article a")
            
            seen_urls = set()
            for elem in paper_elements:
                href = elem.get("href", "")
                if "/papers/" in href and href not in seen_urls:
                    seen_urls.add(href)
                    title = elem.text.strip()
                    if not title:
                        continue
                        
                    results.append({
                        "source": "Hugging Face Daily Papers",
                        "title": title,
                        "description": "Trending paper on Hugging Face.",
                        "url": f"{self.base_url}{href}",
                    })
                    if len(results) >= limit:
                        break
        except Exception as e:
            print(f"Exception during Hugging Face scrape: {e}")
            
        return results

if __name__ == "__main__":
    fetcher = HuggingFaceFetcher()
    res = fetcher.fetch_trending_papers()
    for r in res:
        print(f"{r['title']}\n{r['url']}\n")
