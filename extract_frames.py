"""Download one Open UI recording and save still frames from it."""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

from find_references import CACHE, SECTIONS, fetch, load_section


def find_record(records: list[dict], record_id: str) -> dict:
    for record in records:
        if str(record["id"]) == record_id:
            return record
    raise ValueError(f"No entry with ID {record_id}")


def video_of(record: dict) -> tuple[str, float]:
    """Return the repository path and duration of an entry's recording."""
    for media in record["media"]:
        if media["file"].endswith(".mp4"):
            return "library/" + media["file"], float(media["quality"]["duration"])
    raise ValueError(f"Entry {record['id']} has no recording")


def frame_times(start: float, end: float, *, count: int) -> list[float]:
    """Spread timestamps evenly, sampling the middle of each slice."""
    if count < 1 or not 0 <= start < end:
        raise ValueError("Need count >= 1 and 0 <= start < end")
    step = (end - start) / count
    return [round(start + step * (i + 0.5), 2) for i in range(count)]


def save_frames(video: Path, times: list[float], *, folder: Path) -> list[Path]:
    folder.mkdir(parents=True, exist_ok=True)
    frames = []
    for time in times:
        frame = folder / f"{time:07.2f}s.png"
        command = ["ffmpeg", "-loglevel", "error", "-y", "-ss", str(time)]
        command += ["-i", str(video), "-frames:v", "1", "-vf", "scale=720:-2"]
        subprocess.run([*command, str(frame)], check=True)
        frames.append(frame)
    return frames


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("section", choices=SECTIONS)
    parser.add_argument("id", help="entry ID, keeping any leading zeros")
    parser.add_argument("--count", type=int, default=8)
    parser.add_argument("--start", type=float, default=0.0, help="seconds")
    parser.add_argument("--end", type=float, help="seconds")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg is required. Install it and try again.")
    try:
        record = find_record(load_section(args.section), args.id)
        path, duration = video_of(record)
        end = duration if args.end is None else min(args.end, duration)
        times = frame_times(args.start, end, count=args.count)
        folder = CACHE / "frames" / f"{args.section}-{record['id']}"
        frames = save_frames(fetch(path), times, folder=folder)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f"Could not extract frames: {error}")
    print(f"Recording is {duration:.2f} s long. Frames:")
    print("\n".join(str(frame) for frame in frames))


if __name__ == "__main__":
    main()
