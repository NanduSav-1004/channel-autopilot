"""A ready-to-post Facebook package for each Science Chaya video: the video file, a cover picture and the Malayalam caption, in one folder, sent to Telegram and kept as a GitHub Actions artifact.
(Posting is by hand in Meta Business Suite until a Meta developer app is available.)
usage: python chaya/fbexport.py <content name> <out folder> <video id> [youtube id] [publish time IST 'YYYY-MM-DD HH:MM'] [--send]"""
import importlib
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

LIMIT = 48 * 1024 * 1024      # Telegram bots can send files up to 50 MB


def caption(video: dict, youtube_id: str | None) -> str:
    short = video["orient"] == "tall"
    title = video["title_ml"].replace(" #Shorts", "").replace("#Shorts", "").strip()
    lines = [title, video["title_en"], ""]
    if youtube_id:
        lines += [("YouTube-ലും കാണാം: " if short else "പൂർണ്ണ വീഡിയോ YouTube-ൽ: ") + f"https://youtu.be/{youtube_id}", ""]
    lines += ["സയൻസ് ചായ ☕ നമ്മുടെ ചുറ്റുമുള്ള ശാസ്ത്രം, ലളിതമായി.", "",
              "#ScienceChaya #Malayalam #Science #Kerala" + (" #Reels" if short else "")]
    return "\n".join(lines)


def shrink(src: Path, dst: Path, tall: bool) -> Path:
    """The file itself when small enough for Telegram, otherwise a smaller encode of it (720p)."""
    if src.stat().st_size <= LIMIT:
        shutil.copy(src, dst)
        return dst
    vf = "scale=-2:1280" if tall else "scale=-2:720"
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(src)], capture_output=True, text=True, check=True).stdout)
    kbps = int(LIMIT * 8 / 1000 / max(dur, 1) * 0.9) - 128
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-vf", vf, "-c:v", "libx264", "-b:v", f"{kbps}k", "-preset", "veryfast", "-c:a", "aac", "-b:a", "128k", str(dst)], check=True)
    return dst


def export(video: dict, final: Path, thumb: Path | None, youtube_id: str | None, root: Path, when: str | None = None) -> Path:
    """Write <root>/<id>/{<id>.mp4, cover.jpg, caption.txt, README.txt}; returns the folder."""
    folder = root / video["id"]
    folder.mkdir(parents=True, exist_ok=True)
    tall = video["orient"] == "tall"
    shrink(final, folder / f"{video['id']}.mp4", tall)
    cover = folder / "cover.jpg"
    if thumb and thumb.exists():
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(thumb), "-q:v", "3", str(cover)], check=True)
    else:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "1.5", "-i", str(final), "-frames:v", "1", "-q:v", "3", str(cover)], check=True)
    (folder / "caption.txt").write_text(caption(video, youtube_id), encoding="utf-8")
    (folder / "README.txt").write_text(f"Post this {'Reel' if tall else 'video'} on the Science Chaya Page (Meta Business Suite > Create post > {'Reel' if tall else 'Video'}).\n"
                                       f"Use {video['id']}.mp4, paste caption.txt, cover.jpg is the cover." + (f"\nSchedule for {when} IST (the same time as YouTube)." if when else "") + "\n", encoding="utf-8")
    return folder


def deliver(folder: Path, video: dict, when_text: str | None) -> None:
    """The caption as a plain message (easy to copy), the cover as a photo, the video as a file."""
    from autopilot import notify
    tall = video["orient"] == "tall"
    head = f"📘 Facebook {'Reel' if tall else 'video'} ready: {video['title_en']}" + (f"\nSchedule it for {when_text}." if when_text else "")
    notify.send(head + "\n\n" + (folder / "caption.txt").read_text(encoding="utf-8"))
    notify.send_file(folder / "cover.jpg", "cover", as_photo=True)
    mp4 = next(folder.glob("*.mp4"))
    if not notify.send_file(mp4, video["id"]):
        notify.send(f"⚠️ The video file for {video['id']} did not go through on Telegram. It is saved in the GitHub Actions run under facebook-package, or ask me to send it again.")


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    name, out, vid = args[0], Path(args[1]), args[2]
    yt = args[3] if len(args) > 3 else None
    when = args[4] if len(args) > 4 else None
    from autopilot import env
    env.load_env(ROOT / ".env")
    import os
    if os.environ.get("TELEGRAM_BOT_TOKEN_CHAYA"):
        os.environ["TELEGRAM_BOT_TOKEN"] = os.environ["TELEGRAM_BOT_TOKEN_CHAYA"]
    mod = importlib.import_module(f"chaya.content_{name}")
    video = next(v for v in mod.VIDEOS if v["id"] == vid)
    root = Path.home() / "Documents" / "facebook_export"
    folder = export(video, out / vid / f"{vid}.mp4", out / f"{vid}_thumbnail.png", yt, root, when)
    print("ready:", folder)
    if "--send" in sys.argv:
        deliver(folder, video, when)


if __name__ == "__main__":
    main()
