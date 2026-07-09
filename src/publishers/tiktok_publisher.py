import os
import requests

class TikTokPublisher:
    def __init__(self):
        self.access_token = os.getenv("TIKTOK_ACCESS_TOKEN")
        self.open_id = os.getenv("TIKTOK_OPEN_ID")

    def publish_video(self, video_path, caption):
        """
        Publishes a video to TikTok using the TikTok Content Posting API.
        """
        if not self.access_token or not self.open_id:
            print("TikTok credentials not configured. Skipping upload.")
            return False
            
        if not os.path.exists(video_path):
            print(f"Video file not found: {video_path}")
            return False

        try:
            print(f"Uploading {video_path} to TikTok...")
            
            # Step 1: Initialize the upload
            init_url = "https://open.tiktokapis.com/v2/post/publish/video/init/"
            headers = {
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/json"
            }
            file_size = os.path.getsize(video_path)
            
            init_data = {
                "post_info": {
                    "title": caption,
                    "privacy_level": "PUBLIC_TO_EVERYONE",
                    "disable_duet": False,
                    "disable_comment": False,
                    "disable_stitch": False
                },
                "source_info": {
                    "source": "FILE_UPLOAD",
                    "video_size": file_size,
                    "chunk_size": file_size,
                    "total_chunk_count": 1
                }
            }
            
            init_res = requests.post(init_url, headers=headers, json=init_data)
            if init_res.status_code != 200:
                print(f"Failed to initialize TikTok upload: {init_res.text}")
                return False
                
            init_json = init_res.json()
            upload_url = init_json.get("data", {}).get("upload_url")
            publish_id = init_json.get("data", {}).get("publish_id")
            
            if not upload_url:
                print("No upload URL returned from TikTok.")
                return False
                
            # Step 2: Upload the video file
            with open(video_path, 'rb') as f:
                upload_res = requests.put(
                    upload_url, 
                    headers={"Content-Range": f"bytes 0-{file_size-1}/{file_size}", "Content-Type": "video/mp4"}, 
                    data=f
                )
                
            if upload_res.status_code not in [200, 201]:
                print(f"Failed to upload video chunk to TikTok: {upload_res.text}")
                return False
                
            print(f"Successfully posted video to TikTok! Publish ID: {publish_id}")
            return True
            
        except Exception as e:
            print(f"Exception publishing to TikTok: {e}")
            return False
