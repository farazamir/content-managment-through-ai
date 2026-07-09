import os
import requests

class MetaPublisher:
    def __init__(self):
        self.access_token = os.getenv("META_PAGE_ACCESS_TOKEN")
        self.page_id = os.getenv("META_PAGE_ID")
        self.ig_user_id = os.getenv("META_IG_USER_ID")

    def publish_to_facebook(self, message, image_path=None):
        """
        Publishes a post to a Facebook Page.
        """
        if not self.access_token or not self.page_id:
            print("Meta Facebook credentials not configured.")
            return False

        try:
            if image_path and os.path.exists(image_path):
                # Post photo
                url = f"https://graph.facebook.com/v19.0/{self.page_id}/photos"
                data = {
                    "message": message,
                    "access_token": self.access_token
                }
                with open(image_path, "rb") as img:
                    files = {
                        "source": img
                    }
                    response = requests.post(url, data=data, files=files)
            else:
                # Text only
                url = f"https://graph.facebook.com/v19.0/{self.page_id}/feed"
                data = {
                    "message": message,
                    "access_token": self.access_token
                }
                response = requests.post(url, data=data)

            if response.status_code in [200, 201]:
                print(f"Successfully posted to Facebook: {response.json().get('id')}")
                return True
            else:
                print(f"Failed to post to Facebook: {response.text}")
                return False
        except Exception as e:
            print(f"Exception publishing to Facebook: {e}")
            return False

    def publish_to_instagram(self, image_url, caption):
        """
        Publishes a post to Instagram Business Account.
        Requires public image URL (Graph API limit), not local file.
        """
        if not self.access_token or not self.ig_user_id:
            print("Meta Instagram credentials not configured.")
            return False

        try:
            # 1. Create container
            container_url = f"https://graph.facebook.com/v19.0/{self.ig_user_id}/media"
            container_payload = {
                "image_url": image_url,
                "caption": caption,
                "access_token": self.access_token
            }
            container_res = requests.post(container_url, data=container_payload)
            if container_res.status_code != 200:
                print(f"Failed to create IG container: {container_res.text}")
                return False
                
            creation_id = container_res.json().get("id")

            # 2. Publish container
            publish_url = f"https://graph.facebook.com/v19.0/{self.ig_user_id}/media_publish"
            publish_payload = {
                "creation_id": creation_id,
                "access_token": self.access_token
            }
            publish_res = requests.post(publish_url, data=publish_payload)
            
            if publish_res.status_code == 200:
                print(f"Successfully posted to Instagram: {publish_res.json().get('id')}")
                return True
            else:
                print(f"Failed to publish IG container: {publish_res.text}")
                return False
        except Exception as e:
            print(f"Exception publishing to Instagram: {e}")
            return False

    def publish_reel(self, video_url, caption):
        """
        Publishes a Reel to Instagram Business Account.
        Requires public video URL (Graph API limit).
        """
        if not self.access_token or not self.ig_user_id:
            print("Meta Instagram credentials not configured.")
            return False

        try:
            # 1. Create container
            container_url = f"https://graph.facebook.com/v19.0/{self.ig_user_id}/media"
            container_payload = {
                "video_url": video_url,
                "caption": caption,
                "media_type": "REELS",
                "access_token": self.access_token
            }
            container_res = requests.post(container_url, data=container_payload)
            if container_res.status_code != 200:
                print(f"Failed to create IG Reel container: {container_res.text}")
                return False
                
            creation_id = container_res.json().get("id")

            # 2. Publish container
            # Reels processing is async, so in a real app we'd poll the status before publishing.
            # For this MVP we will try to publish immediately, which might fail if video isn't ready.
            publish_url = f"https://graph.facebook.com/v19.0/{self.ig_user_id}/media_publish"
            publish_payload = {
                "creation_id": creation_id,
                "access_token": self.access_token
            }
            publish_res = requests.post(publish_url, data=publish_payload)
            
            if publish_res.status_code == 200:
                print(f"Successfully posted Reel to Instagram: {publish_res.json().get('id')}")
                return True
            else:
                print(f"Failed to publish IG Reel: {publish_res.text}")
                return False
        except Exception as e:
            print(f"Exception publishing Reel to Instagram: {e}")
            return False
