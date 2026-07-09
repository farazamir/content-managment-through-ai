import tweepy
import os

class XPublisher:
    def __init__(self):
        self.api_key = os.getenv("X_API_KEY")
        self.api_secret = os.getenv("X_API_KEY_SECRET")
        self.access_token = os.getenv("X_ACCESS_TOKEN")
        self.access_secret = os.getenv("X_ACCESS_TOKEN_SECRET")
        
        self.client = None
        self.api = None
        
        if self.api_key and self.api_secret and self.access_token and self.access_secret:
            try:
                # Client for API v2 (Tweets)
                self.client = tweepy.Client(
                    consumer_key=self.api_key,
                    consumer_secret=self.api_secret,
                    access_token=self.access_token,
                    access_token_secret=self.access_secret
                )
                
                # Auth for API v1.1 (Media uploads)
                auth = tweepy.OAuth1UserHandler(
                    self.api_key, self.api_secret,
                    self.access_token, self.access_secret
                )
                self.api = tweepy.API(auth)
            except Exception as e:
                print(f"Error initializing X client: {e}")

    def publish_tweet(self, text, image_path=None):
        """
        Publishes a tweet to X.com. Uploads media if provided.
        """
        if not self.client:
            print("X credentials not configured.")
            return False
            
        try:
            media_ids = []
            if image_path and os.path.exists(image_path) and self.api:
                # Upload image using API v1.1
                media = self.api.media_upload(filename=image_path)
                media_ids.append(media.media_id)
                
            # Create tweet using API v2
            if media_ids:
                response = self.client.create_tweet(text=text, media_ids=media_ids)
            else:
                response = self.client.create_tweet(text=text)
                
            print(f"Successfully posted to X: {response.data.get('id')}")
            return True
        except Exception as e:
            print(f"Exception publishing to X: {e}")
            return False
