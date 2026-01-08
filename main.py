import praw
import yt_dlp
import time
from datetime import datetime
import os

# Reddit API credentials
reddit = praw.Reddit(
    client_id='',
    client_secret='',
    user_agent=''
)

# === CONFIGURATION ===
subreddit_name = 'perfectlycutscreams'
min_upvotes = 1000
video_limit = 2000
max_duration_seconds = 20

# Time range
start_date = '2020-01-1'
end_date = '2025-07-15'
start_time = datetime.strptime(start_date, "%Y-%m-%d")
end_time = datetime.strptime(end_date, "%Y-%m-%d")

# File to store downloaded IDs
downloaded_ids_file = "downloaded_ids.txt"

# Load already downloaded IDs (if file exists)
if os.path.exists(downloaded_ids_file):
    with open(downloaded_ids_file, "r") as f:
        downloaded_ids = set(line.strip() for line in f if line.strip())
else:
    downloaded_ids = set()

subreddit = reddit.subreddit(subreddit_name)
downloaded = 0

for submission in subreddit.top(time_filter='all', limit=100000):
    if downloaded >= video_limit:
        break

    post_time = datetime.utcfromtimestamp(submission.created_utc)

    # Skip if already downloaded
    if submission.id in downloaded_ids:
        continue

    if start_time <= post_time <= end_time:
        if submission.score >= min_upvotes and not submission.over_18:
            video_url = submission.url

            ydl_opts_info = {
                'quiet': True,
                'skip_download': True,
            }

            try:
                with yt_dlp.YoutubeDL(ydl_opts_info) as ydl:
                    info = ydl.extract_info(video_url, download=False)
                    duration = info.get('duration', 0)

                    if duration > max_duration_seconds:
                        continue  # Too long, skip

                safe_title = submission.title[:100].replace('/', '_').replace('\\', '_')
                ydl_opts_download = {
                    'outtmpl': f"{submission.score}_{safe_title}.%(ext)s",
                    'quiet': True,
                }

                with yt_dlp.YoutubeDL(ydl_opts_download) as ydl:
                    ydl.download([video_url])
                    downloaded += 1
                    print(f"[{downloaded}] Downloaded: {video_url}")

                # Save submission ID so it won’t be redownloaded
                with open(downloaded_ids_file, "a") as f:
                    f.write(submission.id + "\n")
                downloaded_ids.add(submission.id)

            except Exception as e:
                print(f"Skipped {video_url}: {e}")
