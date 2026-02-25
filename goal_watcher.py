#!/usr/bin/env python3
"""
Premier League Goal Watcher
===========================
Monitors r/soccer for PL goal clips and posts to Discord.
"""

import json
import re
import requests
from pathlib import Path
from datetime import datetime, timezone
from typing import Optional, List, Dict

# Discord config (from environment)
import os
from dotenv import load_dotenv
load_dotenv()

BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN", "")
CHANNEL_ID = os.getenv("DISCORD_CHANNEL_ID", "")

# Reddit config
SUBREDDIT = "soccer"
USER_AGENT = "PremGoalBot/1.0"

# State file (track seen posts)
STATE_FILE = Path(__file__).parent / "seen_posts.json"

# Premier League teams (for filtering)
PL_TEAMS = [
    "Arsenal", "Aston Villa", "Bournemouth", "Brentford", "Brighton",
    "Chelsea", "Crystal Palace", "Everton", "Fulham", "Ipswich",
    "Leicester", "Liverpool", "Manchester United", "Manchester City",
    "Newcastle", "Nottingham Forest", "Southampton", "Tottenham",
    "West Ham", "Wolves", "Wolverhampton"
]

# Short forms and variations
PL_TEAMS_ALT = [
    "Man United", "Man Utd", "Man City", "MUFC", "MCFC", "LFC",
    "Spurs", "Villa", "Palace", "Toon", "Forest", "Saints",
    "Hammers", "Gunners", "Blues", "Reds", "Foxes"
]

ALL_TEAMS = PL_TEAMS + PL_TEAMS_ALT


def load_seen() -> set:
    """Load seen post IDs."""
    if STATE_FILE.exists():
        try:
            with open(STATE_FILE) as f:
                data = json.load(f)
            return set(data.get('seen', []))
        except:
            pass
    return set()


def save_seen(seen: set):
    """Save seen post IDs (keep last 500)."""
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    # Keep only last 500 to prevent file bloat
    recent = list(seen)[-500:]
    with open(STATE_FILE, 'w') as f:
        json.dump({'seen': recent, 'updated': datetime.now(timezone.utc).isoformat()}, f)


def is_goal_post(title: str) -> bool:
    """
    Check if title matches goal post pattern.
    
    Typical formats:
    - [Team A] 1-0 Team B - Player Name 45'
    - Team A [2]-1 Team B - Player 67' (great goal)
    - Team A 0-[1] Team B - Player 23'
    """
    # Must have score pattern with brackets indicating who scored
    score_pattern = r'\[?\d\]?-\[?\d\]?'
    if not re.search(score_pattern, title):
        return False
    
    # Must have minute marker
    minute_pattern = r"\d+['+]"
    if not re.search(minute_pattern, title):
        return False
    
    return True


def is_premier_league(title: str, flair: str = "") -> bool:
    """Check if post is Premier League related."""
    # Check flair first
    if flair:
        flair_lower = flair.lower()
        if "premier league" in flair_lower or "epl" in flair_lower:
            return True
    
    # Check title for PL team names
    title_lower = title.lower()
    for team in ALL_TEAMS:
        if team.lower() in title_lower:
            return True
    
    return False


def extract_video_url(post: dict) -> Optional[str]:
    """Extract video URL from post data."""
    url = post.get('url', '')
    
    # Direct video links
    if any(host in url for host in ['streamable.com', 'streamja.com', 'streamff.com', 'streamin.one']):
        return url
    
    # Reddit video
    if post.get('is_video') and post.get('media'):
        reddit_video = post.get('media', {}).get('reddit_video', {})
        if reddit_video.get('fallback_url'):
            return reddit_video['fallback_url']
    
    # Check for external links in post
    if 'v.redd.it' in url:
        return url
    
    # Crosspost check
    crosspost = post.get('crosspost_parent_list', [])
    if crosspost:
        return extract_video_url(crosspost[0])
    
    return url if url and not url.startswith('https://www.reddit.com') else None


def fetch_new_posts() -> List[dict]:
    """Fetch new posts from r/soccer."""
    url = f"https://www.reddit.com/r/{SUBREDDIT}/new.json?limit=25"
    headers = {'User-Agent': USER_AGENT}
    
    try:
        resp = requests.get(url, headers=headers, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        
        posts = []
        for child in data.get('data', {}).get('children', []):
            post = child.get('data', {})
            posts.append({
                'id': post.get('id'),
                'title': post.get('title', ''),
                'url': post.get('url', ''),
                'permalink': post.get('permalink', ''),
                'flair': post.get('link_flair_text', ''),
                'created': post.get('created_utc', 0),
                'is_video': post.get('is_video', False),
                'media': post.get('media'),
                'secure_media': post.get('secure_media'),
                'crosspost_parent_list': post.get('crosspost_parent_list', []),
            })
        
        return posts
    except Exception as e:
        print(f"❌ Failed to fetch Reddit: {e}")
        return []


def download_reddit_video(post_data: dict) -> Optional[bytes]:
    """Download Reddit video by fetching video + audio and merging."""
    import subprocess
    import tempfile
    import os
    import uuid
    
    media = post_data.get('secure_media') or post_data.get('media')
    if not media or 'reddit_video' not in media:
        return None
    
    rv = media['reddit_video']
    fallback_url = rv.get('fallback_url', '')
    
    if not fallback_url:
        return None
    
    # Extract video ID from URL
    # Format: https://v.redd.it/VIDEOID/DASH_720.mp4 or CMAF_720.mp4
    try:
        video_id = fallback_url.split('v.redd.it/')[1].split('/')[0]
    except:
        return None
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Referer': 'https://www.reddit.com/'
    }
    
    temp_dir = tempfile.gettempdir()
    uid = uuid.uuid4().hex[:8]
    video_path = os.path.join(temp_dir, f'goal_{uid}_video.mp4')
    audio_path = os.path.join(temp_dir, f'goal_{uid}_audio.m4a')
    merged_path = os.path.join(temp_dir, f'goal_{uid}_merged.mp4')
    
    try:
        # Try different quality levels
        for quality in ['CMAF_480', 'CMAF_720', 'CMAF_360', 'DASH_480', 'DASH_720']:
            video_url = f'https://v.redd.it/{video_id}/{quality}.mp4?source=fallback'
            resp = requests.get(video_url, headers=headers, timeout=30)
            if resp.ok and len(resp.content) > 10000:
                with open(video_path, 'wb') as f:
                    f.write(resp.content)
                print(f"  📥 Got video ({quality}): {len(resp.content) // 1000}KB")
                break
        else:
            print(f"  ⚠️ Could not download video track")
            return None
        
        # Get audio
        for audio_fmt in ['CMAF_AUDIO_128', 'DASH_AUDIO_128', 'DASH_audio']:
            audio_url = f'https://v.redd.it/{video_id}/{audio_fmt}.mp4?source=fallback'
            resp = requests.get(audio_url, headers=headers, timeout=30)
            if resp.ok and len(resp.content) > 5000:
                with open(audio_path, 'wb') as f:
                    f.write(resp.content)
                print(f"  📥 Got audio: {len(resp.content) // 1000}KB")
                break
        
        # Merge with ffmpeg
        if os.path.exists(audio_path):
            cmd = ['ffmpeg', '-y', '-i', video_path, '-i', audio_path, '-c:v', 'copy', '-c:a', 'aac', merged_path]
        else:
            # No audio, just copy video
            cmd = ['ffmpeg', '-y', '-i', video_path, '-c:v', 'copy', merged_path]
        
        result = subprocess.run(cmd, capture_output=True, timeout=60)
        
        if result.returncode == 0 and os.path.exists(merged_path):
            file_size = os.path.getsize(merged_path)
            
            # Compress if too big
            if file_size > 7_500_000:
                print(f"  📦 Compressing {file_size // 1_000_000}MB video...")
                compressed_path = merged_path.replace('.mp4', '_small.mp4')
                compress_cmd = [
                    'ffmpeg', '-y', '-i', merged_path,
                    '-vf', 'scale=-2:360',
                    '-c:v', 'libx264', '-preset', 'fast', '-crf', '30',
                    '-c:a', 'aac', '-b:a', '64k',
                    compressed_path
                ]
                subprocess.run(compress_cmd, capture_output=True, timeout=120)
                if os.path.exists(compressed_path):
                    os.unlink(merged_path)
                    merged_path = compressed_path
            
            with open(merged_path, 'rb') as f:
                data = f.read()
            
            if len(data) > 1000 and len(data) < 8_000_000:
                return data
        
    except Exception as e:
        print(f"  ⚠️ Reddit download failed: {e}")
    finally:
        # Cleanup
        for p in [video_path, audio_path, merged_path]:
            if os.path.exists(p):
                try:
                    os.unlink(p)
                except:
                    pass
    
    return None


def download_streamff(url: str) -> Optional[bytes]:
    """Download video from StreamFF/Streamin sites."""
    import subprocess
    import tempfile
    import os
    import uuid
    import re
    
    # Extract video ID from various URL patterns
    match = re.search(r'(?:streamff|streamin)\.(?:link|com|one|me)/v/([a-zA-Z0-9]+)', url)
    if not match:
        return None
    
    video_id = match.group(1)
    
    # Streamin uses Yandex Disk - need to scrape the actual URL from page
    if 'streamin' in url:
        print(f"  🔍 Fetching Yandex URL from streamin page...")
        headers = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15'}
        try:
            page_resp = requests.get(url, headers=headers, timeout=15)
            if page_resp.ok:
                yandex_match = re.search(r'https://downloader\.disk\.yandex\.ru/[^"\s<>]+\.mp4[^"\s<>]*', page_resp.text)
                if yandex_match:
                    cdn_url = yandex_match.group(0).split('#')[0]  # Remove #t=0.1
                    print(f"  📥 Found Yandex URL")
                else:
                    print(f"  ⚠️ No Yandex URL found in page")
                    return None
            else:
                return None
        except Exception as e:
            print(f"  ⚠️ Failed to scrape streamin: {e}")
            return None
    else:
        # StreamFF uses direct CDN
        cdn_url = f"https://cdn.streamff.one/{video_id}.mp4"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15',
        'Referer': url
    }
    
    print(f"  📥 StreamFF CDN: {cdn_url}")
    
    try:
        resp = requests.get(cdn_url, headers=headers, timeout=60, stream=True)
        if not resp.ok:
            print(f"  ⚠️ StreamFF download failed: {resp.status_code}")
            return None
        
        # Stream to temp file
        temp_path = os.path.join(tempfile.gettempdir(), f'goal_{uuid.uuid4().hex[:8]}.mp4')
        with open(temp_path, 'wb') as f:
            for chunk in resp.iter_content(chunk_size=1024*1024):
                f.write(chunk)
        
        file_size = os.path.getsize(temp_path)
        print(f"  📥 Downloaded: {file_size / 1024 / 1024:.1f} MB")
        
        # Compress if too large
        if file_size > 7_500_000:
            print(f"  📦 Compressing...")
            compressed_path = temp_path.replace('.mp4', '_small.mp4')
            compress_cmd = [
                'ffmpeg', '-y', '-i', temp_path,
                '-vf', 'scale=-2:480',
                '-c:v', 'libx264', '-preset', 'fast', '-crf', '28',
                '-c:a', 'aac', '-b:a', '96k',
                compressed_path
            ]
            result = subprocess.run(compress_cmd, capture_output=True, timeout=120)
            
            if result.returncode == 0 and os.path.exists(compressed_path):
                os.unlink(temp_path)
                temp_path = compressed_path
                new_size = os.path.getsize(temp_path)
                print(f"  📦 Compressed: {new_size / 1024 / 1024:.1f} MB")
        
        with open(temp_path, 'rb') as f:
            data = f.read()
        
        os.unlink(temp_path)
        
        if len(data) > 1000 and len(data) < 8_000_000:
            return data
        else:
            print(f"  ⚠️ Video still too large after compression: {len(data) / 1024 / 1024:.1f} MB")
            return None
            
    except Exception as e:
        print(f"  ⚠️ StreamFF download error: {e}")
        return None


def download_video(url: str, reddit_url: str = None, post_data: dict = None) -> Optional[bytes]:
    """Download video from various sources."""
    import subprocess
    import tempfile
    import os
    import uuid
    
    # Try Reddit direct download first if we have post data
    if post_data and 'v.redd.it' in url:
        result = download_reddit_video(post_data)
        if result:
            return result
    
    # Try StreamFF/Streamin direct download
    if any(h in url for h in ['streamff', 'streamin']):
        result = download_streamff(url)
        if result:
            return result
    
    # Fall back to yt-dlp for Streamable, etc.
    try:
        temp_path = os.path.join(tempfile.gettempdir(), f'goal_{uuid.uuid4().hex[:8]}.mp4')
        
        cmd = [
            'yt-dlp',
            '-f', 'worst[height>=360]/worst',
            '--merge-output-format', 'mp4',
            '-o', temp_path,
            '--no-playlist',
            '--socket-timeout', '30',
            '--retries', '3',
            '--user-agent', USER_AGENT,
            url
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        
        if result.returncode == 0 and os.path.exists(temp_path):
            file_size = os.path.getsize(temp_path)
            
            if file_size > 7_500_000:
                print(f"  📦 Compressing {file_size // 1_000_000}MB video...")
                compressed_path = temp_path.replace('.mp4', '_compressed.mp4')
                compress_cmd = [
                    'ffmpeg', '-y', '-i', temp_path,
                    '-vf', 'scale=-2:480',
                    '-c:v', 'libx264', '-preset', 'fast', '-crf', '28',
                    '-c:a', 'aac', '-b:a', '96k',
                    compressed_path
                ]
                compress_result = subprocess.run(compress_cmd, capture_output=True, timeout=120)
                
                if compress_result.returncode == 0 and os.path.exists(compressed_path):
                    os.unlink(temp_path)
                    temp_path = compressed_path
            
            with open(temp_path, 'rb') as f:
                data = f.read()
            os.unlink(temp_path)
            
            if len(data) > 1000 and len(data) < 8_000_000:
                return data
            else:
                print(f"  ⚠️ Video too large: {len(data) // 1_000_000}MB (limit 8MB)")
        else:
            if result.stderr:
                print(f"  ⚠️ yt-dlp failed: {result.stderr[:100]}")
                
    except subprocess.TimeoutExpired:
        print(f"  ⚠️ Download timeout")
    except Exception as e:
        print(f"  ⚠️ Download failed: {e}")
    
    return None


def post_to_discord(title: str, video_url: str, reddit_url: str, post_data: dict = None) -> bool:
    """Post goal to Discord with video attachment."""
    headers = {
        "Authorization": f"Bot {BOT_TOKEN}",
    }
    
    # Try to download the video
    print(f"  📥 Downloading video from {video_url[:50]}...")
    video_data = download_video(video_url, reddit_url, post_data)
    
    if video_data and len(video_data) < 8_000_000:  # Discord bot limit ~8MB
        # Upload with video attachment
        message = f"⚽ **GOAL!**\n{title}"
        
        files = {
            'file': ('goal.mp4', video_data, 'video/mp4'),
        }
        data = {
            'content': message[:2000],
        }
        
        try:
            r = requests.post(
                f"https://discord.com/api/v10/channels/{CHANNEL_ID}/messages",
                headers=headers, data=data, files=files, timeout=120
            )
            if r.status_code in (200, 201):
                print(f"✅ Posted with video: {title[:50]}...")
                return True
            else:
                print(f"❌ Discord error {r.status_code}: {r.text[:100]}")
        except Exception as e:
            print(f"❌ Discord exception: {e}")
    
    # Fallback: just post the link
    print(f"  ⚠️ Falling back to link (download failed or too large)")
    headers["Content-Type"] = "application/json"
    message = f"⚽ **GOAL!**\n{title}\n\n{video_url}"
    payload = {'content': message[:2000]}
    
    try:
        r = requests.post(
            f"https://discord.com/api/v10/channels/{CHANNEL_ID}/messages",
            headers=headers, json=payload, timeout=15
        )
        if r.status_code in (200, 201):
            print(f"✅ Posted link: {title[:50]}...")
            return True
        else:
            print(f"❌ Discord error {r.status_code}: {r.text[:100]}")
            return False
    except Exception as e:
        print(f"❌ Discord exception: {e}")
        return False


def run_watcher(verbose: bool = True):
    """Main watcher loop."""
    if verbose:
        print("=" * 60)
        print("PREMIER LEAGUE GOAL WATCHER")
        print("=" * 60)
        print(f"Time: {datetime.now(timezone.utc).strftime('%H:%M UTC')}")
        print()
    
    seen = load_seen()
    posts = fetch_new_posts()
    
    if verbose:
        print(f"Fetched {len(posts)} posts from r/soccer")
    
    new_goals = []
    
    for post in posts:
        post_id = post['id']
        title = post['title']
        flair = post['flair']
        
        # Skip if already seen
        if post_id in seen:
            continue
        
        # Check if it's a goal post
        if not is_goal_post(title):
            continue
        
        # Check if Premier League
        if not is_premier_league(title, flair):
            continue
        
        # Extract video URL
        video_url = extract_video_url(post)
        if not video_url:
            continue
        
        reddit_url = f"https://reddit.com{post['permalink']}"
        
        new_goals.append({
            'id': post_id,
            'title': title,
            'video_url': video_url,
            'reddit_url': reddit_url,
            'post_data': post,  # Pass full post data for Reddit video download
        })
    
    if verbose:
        print(f"Found {len(new_goals)} new PL goal(s)")
    
    # Post to Discord
    for goal in new_goals:
        success = post_to_discord(goal['title'], goal['video_url'], goal['reddit_url'], goal.get('post_data'))
        if success:
            seen.add(goal['id'])
    
    # Save state
    save_seen(seen)
    
    if verbose:
        print()
        print("=" * 60)
        print(f"COMPLETE — {len(new_goals)} goal(s) posted")
        print("=" * 60)
    
    return new_goals


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Premier League Goal Watcher")
    parser.add_argument("--quiet", action="store_true", help="Less output")
    parser.add_argument("--test", action="store_true", help="Test Discord post")
    args = parser.parse_args()
    
    if args.test:
        # Send test message
        post_to_discord(
            "[Arsenal] 1-0 Chelsea - Saka 23' (great goal)",
            "https://streamable.com/test",
            "https://reddit.com/r/soccer/test"
        )
    else:
        run_watcher(verbose=not args.quiet)
