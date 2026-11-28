"""Make Facebook packages for every Science Chaya video already on YouTube (oldest first) and send them to Telegram, a pause between videos.
usage: python chaya/fbbacklog.py [--send]   (folders go to ~/Documents/facebook_export)"""
import importlib
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))
from autopilot import env
from chaya import fbexport
from chaya import thumb as poster

H = Path.home() / "Documents"
# (content module, video id, output folder holding the final file, YouTube id, date it goes public IST)
LIST = [("monsoon", "monsoon_long", H / "chaya_output", "SWCHDNIySR0", "20 Nov"), ("monsoon", "monsoon_s1", H / "chaya_output", "7yEDwTVh7xM", "21 Nov"), ("monsoon", "monsoon_s2", H / "chaya_output", "cdU-tww2vR4", "22 Nov"),
        ("electricity", "electricity_long", H / "chaya_output_v3", "E2aHfL9uSCE", "23 Nov"), ("electricity", "electricity_s1", H / "chaya_output_v3", "vjHS9v4poJ4", "24 Nov"), ("monsoon", "monsoon_s3", H / "chaya_output_v3", "3WazhRtnFgU", "25 Nov"),
        ("electricity", "electricity_s2", H / "chaya_output_v3", "so6MVP78UNY", "26 Nov"), ("electricity", "electricity_s3", H / "chaya_output_v3", "Dle-2M5PmkU", "27 Nov"), ("batch_shorts", "petrichor_s", H / "chaya_output_v3", "X2th9XkrdeU", "28 Nov"),
        ("batch_alerts", "alerts_long", H / "chaya_output_v3", "bY0iv5IuTo4", "29 Nov")]

if __name__ == "__main__":
    env.load_env(ROOT / ".env")
    import os
    if os.environ.get("TELEGRAM_BOT_TOKEN_CHAYA"):
        os.environ["TELEGRAM_BOT_TOKEN"] = os.environ["TELEGRAM_BOT_TOKEN_CHAYA"]
    for name, vid, out, yt, day in LIST:
        video = next(v for v in importlib.import_module(f"chaya.content_{name}").VIDEOS if v["id"] == vid)
        thumb = out / f"{vid}_thumbnail.png"
        if vid in poster.ART:                       # the new poster thumbnail for long videos
            thumb = Path("/tmp") / f"{vid}_poster.png"
            poster.render(vid, thumb)
        folder = fbexport.export(video, out / vid / f"{vid}.mp4", thumb, yt, H / "facebook_export", None)
        print("ready:", folder, flush=True)
        if "--send" in sys.argv:
            fbexport.deliver(folder, video, f"YouTube date {day} (post it now, it is already up)")
            time.sleep(12)
