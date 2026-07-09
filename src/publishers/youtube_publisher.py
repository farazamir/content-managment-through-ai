import os
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google.oauth2.credentials import Credentials

class YouTubePublisher:
    def __init__(self):
        # Assumes OAuth credentials have been generated and saved
        self.token_file = 'token.json'
        self.youtube = None
        
        if os.path.exists(self.token_file):
            try:
                creds = Credentials.from_authorized_user_file(self.token_file, ['https://www.googleapis.com/auth/youtube.upload'])
                self.youtube = build('youtube', 'v3', credentials=creds)
            except Exception as e:
                print(f"Error initializing YouTube API client: {e}")
        else:
            print("YouTube token.json not found. OAuth required.")

    def publish_short(self, video_path, title, description=""):
        """
        Publishes a video to YouTube Shorts.
        For a video to be recognized as a Short, it must be < 60s, have a vertical aspect ratio,
        and optionally have #Shorts in the title/desc.
        """
        if not self.youtube:
            print("YouTube API not initialized. Skipping upload.")
            return False
            
        if not os.path.exists(video_path):
            print(f"Video file not found: {video_path}")
            return False

        try:
            print(f"Uploading {video_path} to YouTube Shorts...")
            
            body = {
                'snippet': {
                    'title': f"{title} #Shorts",
                    'description': description,
                    'tags': ['Shorts', 'viral'],
                    'categoryId': '22' # People & Blogs
                },
                'status': {
                    'privacyStatus': 'public',
                    'selfDeclaredMadeForKids': False
                }
            }
            
            media = MediaFileUpload(video_path, chunksize=-1, resumable=True, mimetype="video/mp4")
            
            request = self.youtube.videos().insert(
                part=",".join(body.keys()),
                body=body,
                media_body=media
            )
            
            response = request.execute()
            print(f"Successfully posted YouTube Short! Video ID: {response['id']}")
            return True
            
        except Exception as e:
            print(f"Exception publishing to YouTube: {e}")
            return False
