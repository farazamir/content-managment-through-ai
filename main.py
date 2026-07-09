import argparse
import os
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Load Env Vars
load_dotenv()

from src.fetchers.github_fetcher import GitHubFetcher
from src.fetchers.reddit_fetcher import RedditFetcher
from src.fetchers.huggingface_fetcher import HuggingFaceFetcher
from src.fetchers.search_fetcher import SearchFetcher
from src.generators.content_generator import ContentGenerator
from src.generators.media_generator import MediaGenerator
from src.managers.queue_manager import QueueManager
from src.managers.review_manager import ReviewManager
from src.publishers.meta_publisher import MetaPublisher
from src.publishers.x_publisher import XPublisher
from src.publishers.tiktok_publisher import TikTokPublisher
from src.publishers.youtube_publisher import YouTubePublisher
from src.fetchers.youtube_fetcher import YouTubeFetcher
from src.generators.video_editor import VideoEditor

def fetch_data(topic):
    print(f"Fetching data for topic: '{topic}'...")
    raw_data = ""
    
    # GitHub
    gh = GitHubFetcher()
    gh_data = gh.fetch_trending_repos(topic=topic, limit=2)
    if gh_data:
        raw_data += f"\nGitHub Trending:\n{gh_data}"
        
    # Reddit
    rd = RedditFetcher()
    rd_data = rd.fetch_top_posts(topic=topic, limit=2)
    if rd_data:
        raw_data += f"\nReddit Top Posts:\n{rd_data}"
        
    # HuggingFace
    hf = HuggingFaceFetcher()
    hf_data = hf.fetch_trending_papers(limit=2)
    if hf_data:
        raw_data += f"\nHuggingFace Daily:\n{hf_data}"
        
    # Search
    sr = SearchFetcher()
    sr_data = sr.fetch_news(topic=topic, limit=2)
    if sr_data:
        raw_data += f"\nWeb Search:\n{sr_data}"
        
    return raw_data

def cmd_draft(args):
    """
    Fetches data, generates content, schedules in queue, and creates review MD files.
    """
    topic = args.topic
    
    # 1. Fetch
    raw_data = fetch_data(topic)
    if not raw_data:
        print("No data found for this topic. Exiting.")
        return
        
    # 2. Generate
    print("Generating AI Content...")
    content_gen = ContentGenerator()
    media_gen = MediaGenerator()
    
    platforms = ["X", "Facebook"]
    queue = QueueManager()
    
    os.makedirs("assets", exist_ok=True)
    
    for i, platform in enumerate(platforms):
        post_content = content_gen.generate_post(raw_data, platform)
        
        # Determine schedule date (spread over next few days)
        schedule_date = (datetime.utcnow() + timedelta(days=i+1)).strftime("%Y-%m-%d")
        
        # Generate Image based on content
        image_path = os.path.join("assets", f"img_{topic.replace(' ', '_')}_{platform}.png")
        image_path = media_gen.generate_image(f"An image representing: {topic}", image_path)
        
        if not image_path:
            image_path = "None"
            
        # 3. Queue
        print(f"Scheduling {platform} post for {schedule_date}...")
        queue.append_post(schedule_date, platform, topic, post_content, image_path, "Draft")
        
    # 4. Review Files
    print("Generating Review Markdown files...")
    review = ReviewManager()
    review.generate_review_files()
    print("Done! Check the 'reviews' folder.")

def cmd_sync(args):
    """
    Syncs approved Markdown files back to Google Sheets.
    """
    review = ReviewManager()
    review.sync_reviews_to_sheet()

def cmd_publish(args):
    """
    Checks the queue for approved posts scheduled for today and publishes them.
    """
    queue = QueueManager()
    today = datetime.utcnow().strftime("%Y-%m-%d")
    
    posts = queue.get_scheduled_posts(target_date=today, target_status="Approved")
    
    if not posts:
        print(f"No approved posts found for today ({today}).")
        return
        
    meta = MetaPublisher()
    x = XPublisher()
    
    for post in posts:
        print(f"Publishing to {post['platform']}...")
        if post['platform'].lower() == "facebook":
            img = post['image_path'] if post['image_path'] != "None" else None
            meta.publish_to_facebook(post['content'], img)
            
        elif post['platform'].lower() == "x":
            img = post['image_path'] if post['image_path'] != "None" else None
            x.publish_tweet(post['content'], img)
            
        # Mark as published
        queue.update_status(post['row_index'], "Published")
        
    print("Publishing complete.")

def cmd_video_agent(args):
    """
    Downloads a video from a URL, finds the best moments, edits them, and publishes to multiple platforms.
    """
    video_url = args.url
    print(f"Starting Video Agent for URL: {video_url}")
    
    # 1. Fetch
    fetcher = YouTubeFetcher()
    video_path = fetcher.fetch_video(video_url)
    
    if not video_path:
        print("Failed to download video. Exiting.")
        return
        
    # 2. Edit
    print("Initializing Video Editor...")
    editor = VideoEditor()
    output_files = editor.process_video(video_path)
    
    if not output_files:
        print("No viral moments generated. Exiting.")
        return
        
    # 3. Publish
    print(f"Generated {len(output_files)} clips. Starting publishing sequence...")
    tiktok = TikTokPublisher()
    youtube = YouTubePublisher()
    meta = MetaPublisher()
    x = XPublisher()
    
    for clip_path in output_files:
        # Get a simple caption based on the filename
        clip_name = os.path.basename(clip_path).replace('.mp4', '').replace('_', ' ')
        caption = f"Check out this highlight: {clip_name}! #viral #shorts"
        
        print(f"Publishing {clip_name}...")
        
        # Publish to TikTok
        tiktok.publish_video(clip_path, caption)
        
        # Publish to YouTube Shorts
        youtube.publish_short(clip_path, title=clip_name, description=caption)
        
        # Publish to Instagram Reels (Note: Requires public URL, this may fail if local path is passed)
        # We will attempt it anyway as a placeholder
        # meta.publish_reel(clip_path, caption)
        
        # Publish to X
        # X media upload for videos is limited to specific sizes/formats, but we'll try standard media upload
        # x.publish_tweet(text=caption, image_path=clip_path)

    print("Video Agent process complete.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Content Management Platform CLI")
    subparsers = parser.add_subparsers(dest="command")
    
    # Draft Command
    parser_draft = subparsers.add_parser('draft', help="Draft new posts")
    parser_draft.add_argument('--topic', type=str, required=True, help="Topic to search and write about")
    
    # Sync Command
    parser_sync = subparsers.add_parser('sync', help="Sync approved reviews to Sheet")
    
    # Publish Command
    parser_publish = subparsers.add_parser('publish', help="Publish today's approved posts")
    
    # Video Agent Command
    parser_video = subparsers.add_parser('video-agent', help="Automated video clipping and publishing")
    parser_video.add_argument('--url', type=str, required=True, help="YouTube or Podcast URL")
    
    args = parser.parse_args()
    
    if args.command == 'draft':
        cmd_draft(args)
    elif args.command == 'sync':
        cmd_sync(args)
    elif args.command == 'publish':
        cmd_publish(args)
    elif args.command == 'video-agent':
        cmd_video_agent(args)
    else:
        parser.print_help()
