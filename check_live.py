"""Post to Discord when a YouTube channel goes live. Standard library only."""
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

CHANNEL_ID = os.environ.get("YOUTUBE_CHANNEL_ID", "UCt18vhBUxo5c2SToJ4p41NA")
STATE_FILE = Path(__file__).with_name("last_live.json")
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
    "Cookie": "SOCS=CAI",
}


def fetch(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=30) as response:
        return response.read().decode("utf-8", "replace")


def parse_live(html):
    """Return the video ID when the channel's /live page shows a running stream, else None."""
    canonical = re.search(r'<link rel="canonical" href="https://www\.youtube\.com/([^"]+)"', html)
    if not canonical:
        raise RuntimeError("YouTube returned an unexpected page, so live status is unknown")
    video = re.fullmatch(r"watch\?v=([\w-]{11})", canonical.group(1))
    if not video:
        return None
    # /live also shows scheduled streams, so read the main video's own status.
    count = re.search(r'"videoViewCountRenderer":\{.{0,300}', html)
    details = re.search(r'"videoDetails":\{"videoId":.{0,400}', html)
    running = (count and "watching now" in count.group()) or (
        details and '"isLive":true' in details.group() and '"isUpcoming":true' not in details.group()
    )
    if not running:
        return None
    return video.group(1)


def get_title(video_id):
    watch = f"https://www.youtube.com/watch?v={video_id}"
    query = urllib.parse.urlencode({"url": watch, "format": "json"})
    try:
        return json.loads(fetch(f"https://www.youtube.com/oembed?{query}"))["title"]
    except Exception:
        return "Live now"


def build_message(video_id, title, role_id):
    url = f"https://www.youtube.com/watch?v={video_id}"
    ping = f"<@&{role_id}> " if role_id else ""
    return {
        "username": "BurnPlays Live",
        "content": f"{ping}\U0001F534 **BurnPlays is LIVE!** Come hang out:\n{url}",
        "embeds": [{
            "title": title[:256],
            "url": url,
            "color": 0xF0481E,
            "image": {"url": f"https://i.ytimg.com/vi/{video_id}/hqdefault.jpg"},
        }],
        "allowed_mentions": {"parse": [], "roles": [role_id] if role_id else []},
    }


def post(webhook, message):
    request = urllib.request.Request(
        webhook,
        data=json.dumps(message).encode(),
        headers={"Content-Type": "application/json", "User-Agent": "burnplays-live-alerts"},
    )
    urllib.request.urlopen(request, timeout=30).close()


def main():
    webhook = os.environ.get("DISCORD_WEBHOOK", "").strip()
    if os.environ.get("SEND_TEST") == "true":
        post(webhook, {"username": "BurnPlays Live", "content": "\u2705 Live alerts are connected. This is a test, no stream right now."})
        print("Test message sent")
        return
    dry_run = os.environ.get("DRY_RUN_CHANNEL", "").strip()
    video_id = parse_live(fetch(f"https://www.youtube.com/channel/{dry_run or CHANNEL_ID}/live"))
    if dry_run:
        print(f"Dry run for {dry_run}: {video_id or 'not live'}")
        return
    if not video_id:
        print("Not live")
        return
    last = json.loads(STATE_FILE.read_text()).get("video_id") if STATE_FILE.exists() else None
    if video_id == last:
        print(f"Already announced {video_id}")
        return
    message = build_message(video_id, get_title(video_id), os.environ.get("LIVE_ROLE_ID", "").strip())
    if not webhook:
        sys.exit(f"{video_id} is live but DISCORD_WEBHOOK is not set")
    post(webhook, message)
    STATE_FILE.write_text(json.dumps({"video_id": video_id}) + "\n")
    print(f"Announced {video_id}")


if __name__ == "__main__":
    main()
