"""
Video downloader module — wraps yt-dlp with no artificial limits.
Supports virtually every site yt-dlp supports (YouTube, Vimeo, Twitter/X,
Facebook, TikTok, Instagram, Dailymotion, and thousands more).
"""

import os
import subprocess
import sys
import tempfile


def download_video(url: str, output_dir: str | None = None) -> str:
    """Download a video from *any* URL and return the local file path.

    Uses yt-dlp under the hood.  No format, size, or duration limits are
    imposed — whatever yt-dlp can grab, this function will grab.

    Parameters
    ----------
    url : str
        The webpage / direct-video URL.
    output_dir : str | None
        Directory to save the file to.  Defaults to a new temp directory.

    Returns
    -------
    str
        Absolute path to the downloaded video file.
    """
    if output_dir is None:
        output_dir = tempfile.mkdtemp(prefix="vidtranscribe_")
    os.makedirs(output_dir, exist_ok=True)

    output_template = os.path.join(output_dir, "%(title)s.%(ext)s")

    cmd = [
        sys.executable, "-m", "yt_dlp",
        "--no-playlist",
        "--no-overwrites",
        "--restrict-filenames",
        "-o", output_template,
        "--print", "after_move:filepath",
        url,
    ]

    print(f"[downloader] Fetching: {url}")
    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        raise RuntimeError(
            f"yt-dlp failed (exit {result.returncode}):\n{result.stderr.strip()}"
        )

    filepath = result.stdout.strip().splitlines()[-1]
    print(f"[downloader] Saved to: {filepath}")
    return filepath


def extract_audio(video_path: str, audio_format: str = "wav") -> str:
    """Extract the audio track from a video file using yt-dlp / ffmpeg.

    Parameters
    ----------
    video_path : str
        Path to the downloaded video.
    audio_format : str
        Target audio format (default ``wav`` — best for Whisper).

    Returns
    -------
    str
        Absolute path to the extracted audio file.
    """
    base, _ = os.path.splitext(video_path)
    audio_path = f"{base}.{audio_format}"

    cmd = [
        "ffmpeg", "-y",
        "-i", video_path,
        "-vn",
        "-acodec", "pcm_s16le" if audio_format == "wav" else "libmp3lame",
        "-ar", "16000",
        "-ac", "1",
        audio_path,
    ]

    print(f"[downloader] Extracting audio → {audio_path}")
    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        raise RuntimeError(
            f"ffmpeg failed (exit {result.returncode}):\n{result.stderr.strip()}"
        )

    print(f"[downloader] Audio ready: {audio_path}")
    return audio_path
