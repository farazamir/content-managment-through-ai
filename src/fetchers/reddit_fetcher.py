import praw
import os

class RedditFetcher:
    def __init__(self):
        client_id = os.getenv("REDDIT_CLIENT_ID")
        client_secret = os.getenv("REDDIT_CLIENT_SECRET")
        user_agent = os.getenv("REDDIT_USER_AGENT", "ContentManager/1.0")
        
        self.reddit = None
        if client_id and client_secret:
            self.reddit = praw.Reddit(
                client_id=client_id,
                client_secret=client_secret,
                user_agent=user_agent
            )

    def fetch_top_posts(self, topic="impact ai", subreddits=["artificial", "MachineLearning", "technology"], limit=5):
        """
        Fetches top posts from specific subreddits matching a query.
        """
        if not self.reddit:
            print("Reddit API credentials not configured.")
            return []
            
        results = []
        try:
            # We search across multiple subreddits
            sub_str = "+".join(subreddits)
            subreddit = self.reddit.subreddit(sub_str)
            
            for submission in subreddit.search(topic, sort="hot", limit=limit):
                if not submission.is_self: # If it has a link
                    url = submission.url
                else:
                    url = f"https://reddit.com{submission.permalink}"
                    
                results.append({
                    "source": f"Reddit (r/{submission.subreddit.display_name})",
                    "title": submission.title,
                    "description": submission.selftext[:500] + "..." if submission.selftext else "",
                    "url": url,
                    "score": submission.score
                })
        except Exception as e:
            print(f"Error fetching from Reddit: {e}")
            
        return results

if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    
    fetcher = RedditFetcher()
    res = fetcher.fetch_top_posts(topic="AI impact")
    for r in res:
        print(f"[{r['source']}] {r['title']} - Score: {r['score']}")
