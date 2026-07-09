import os
import glob
from datetime import datetime
from src.managers.queue_manager import QueueManager

class ReviewManager:
    def __init__(self, reviews_dir="reviews"):
        self.reviews_dir = reviews_dir
        if not os.path.exists(self.reviews_dir):
            os.makedirs(self.reviews_dir)
            
        self.queue = QueueManager()

    def generate_review_files(self):
        """
        Reads 'Draft' posts from Google Sheets and generates .md files for review.
        """
        drafts = self.queue.get_scheduled_posts(target_status="Draft")
        if not drafts:
            print("No drafts found in the queue.")
            return

        count = 0
        for draft in drafts:
            # Create a safe filename
            safe_title = "".join([c if c.isalnum() else "_" for c in draft['topic'][:20]])
            filename = f"{draft['date']}_{draft['platform']}_{safe_title}.md"
            filepath = os.path.join(self.reviews_dir, filename)
            
            # YAML Frontmatter
            content = f"""---
row_index: {draft['row_index']}
date: '{draft['date']}'
platform: '{draft['platform']}'
topic: '{draft['topic']}'
status: '{draft['status']}'
image_path: '{draft['image_path']}'
---

# Content for {draft['platform']}

{draft['content']}
"""
            with open(filepath, "w") as f:
                f.write(content)
            count += 1
            
        print(f"Generated {count} markdown files for review in '{self.reviews_dir}'.")

    def sync_reviews_to_sheet(self):
        """
        Reads all .md files in the reviews directory. If status changed to 'Approved',
        it updates the Google Sheet and moves the file to an 'archived' folder.
        """
        archive_dir = os.path.join(self.reviews_dir, "archived")
        if not os.path.exists(archive_dir):
            os.makedirs(archive_dir)

        md_files = glob.glob(os.path.join(self.reviews_dir, "*.md"))
        count = 0
        
        for filepath in md_files:
            with open(filepath, "r") as f:
                lines = f.readlines()
                
            # Basic YAML frontmatter parser
            if not lines or not lines[0].startswith("---"):
                continue
                
            metadata = {}
            in_frontmatter = True
            for line in lines[1:]:
                if line.startswith("---"):
                    in_frontmatter = False
                    break
                if ":" in line:
                    key, val = line.split(":", 1)
                    metadata[key.strip()] = val.strip().strip("'").strip('"')

            row_index = int(metadata.get("row_index", 0))
            status = metadata.get("status", "")
            
            if row_index > 0 and status.lower() == "approved":
                print(f"Syncing Approved status for row {row_index}...")
                success = self.queue.update_status(row_index, "Approved")
                
                if success:
                    # Move to archive
                    filename = os.path.basename(filepath)
                    os.rename(filepath, os.path.join(archive_dir, filename))
                    count += 1
                else:
                    print(f"Failed to update sheet for {filepath}")

        print(f"Synced {count} approved posts to Google Sheets.")

if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    manager = ReviewManager()
    manager.generate_review_files()
