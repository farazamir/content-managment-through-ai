import os
import yt_dlp

class YouTubeFetcher:
    def __init__(self, output_dir="assets/downloads"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def fetch_video(self, url):
        """
        Downloads a video (or podcast) from the provided URL using yt-dlp.
        Returns the path to the downloaded file.
        """
        print(f"Downloading video from {url}...")
        
        ydl_opts = {
            'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
            'outtmpl': os.path.join(self.output_dir, '%(title)s.%(ext)s'),
            'quiet': False,
            'no_warnings': True,
        }
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info_dict = ydl.extract_info(url, download=True)
                # yt-dlp's outtmpl processing to get exact file path
                filename = ydl.prepare_filename(info_dict)
                
                # In some cases where merging happens, the extension might change to .mp4 or .mkv.
                # Since we requested mp4, let's just make sure the file exists.
                if not os.path.exists(filename):
                    # Check if it was saved as .mp4
                    base, _ = os.path.splitext(filename)
                    if os.path.exists(base + ".mp4"):
                        filename = base + ".mp4"
                    elif os.path.exists(base + ".mkv"):
                        filename = base + ".mkv"
                        
                print(f"Downloaded successfully: {filename}")
                return filename
        except Exception as e:
            print(f"Error downloading {url}: {e}")
            return None

if __name__ == "__main__":
    fetcher = YouTubeFetcher()
    # Test with a short video (e.g. YouTube shorts)
    # fetcher.fetch_video("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
