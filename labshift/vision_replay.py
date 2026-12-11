"""Read an authorized local recording and emit only aggregate person observations."""

from __future__ import annotations

import argparse
from datetime import timedelta
import json
import math
from pathlib import Path
from time import perf_counter

from .monitoring import _timestamp, apply_sample


def _local_recording(path: Path) -> Path:
    try:
        clip = path.expanduser().resolve(strict=True)
        if not clip.is_file():
            raise ValueError("The clip must be a local video file.")
        with clip.open("rb") as stream:
            header = stream.read(12)
    except OSError as error:
        raise ValueError("The clip must be a readable local video file.") from error
    extension = clip.suffix.lower()
    if extension in {".mp4", ".mov", ".m4v"} and header[4:8] == b"ftyp":
        return clip
    if extension == ".avi" and header[:4] == b"RIFF" and header[8:12] == b"AVI ":
        return clip
    if extension == ".webm" and header[:4] == bytes.fromhex("1a45dfa3"):
        return clip
    raise ValueError("Supported clips are local MP4, MOV, M4V, AVI, and WebM files.")


def analyze_clip(
    path: Path,
    *,
    started_at: str,
    authorized: bool,
    sample_interval_seconds: float = 1.5,
    max_samples: int = 20,
) -> dict:
    """Run the bundled OpenCV HOG person detector without storing frames.

    The detector provides a positive safety signal. Empty frames from this
    uncalibrated detector have zero vacancy confidence. The timestamps
    describe the file replay clock, which is separate from live room time.
    """
    if authorized is not True:
        raise ValueError("Processing requires explicit authorization for the local recording.")
    if not math.isfinite(sample_interval_seconds) or not 0.25 <= sample_interval_seconds <= 3:
        raise ValueError("The sampling interval must be between 0.25 and 3 seconds.")
    if type(max_samples) is not int or not 1 <= max_samples <= 120:
        raise ValueError("The replay allows between 1 and 120 sampled frames.")
    start = _timestamp(started_at)
    clip = _local_recording(path)
    try:
        import cv2
    except (ImportError, OSError) as error:
        raise RuntimeError("Offline clip inference requires a local OpenCV 4 installation.") from error
    if not hasattr(cv2, "HOGDescriptor_getDefaultPeopleDetector"):
        raise RuntimeError("This OpenCV installation does not provide the HOG people detector.")

    detector = cv2.HOGDescriptor()
    detector.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())
    capture = cv2.VideoCapture(str(clip))
    began = perf_counter()
    samples = []
    prior = None
    try:
        if not capture.isOpened():
            raise ValueError("OpenCV could not open the local recording.")
        fps = capture.get(cv2.CAP_PROP_FPS)
        if not math.isfinite(fps) or not 1 <= fps <= 240:
            raise ValueError("The recording needs a supported frame rate.")
        stride = max(1, round(fps * sample_interval_seconds))
        for index in range(max_samples):
            if index and not all(capture.grab() for _ in range(stride - 1)):
                break
            found, frame = capture.read()
            if not found:
                break
            height, width = frame.shape[:2]
            scale = min(1, 640 / max(width, height))
            if scale < 1:
                frame = cv2.resize(frame, (round(width * scale), round(height * scale)))
            count = 0
            if frame.shape[0] >= 128 and frame.shape[1] >= 64:
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                rectangles, _ = detector.detectMultiScale(
                    gray, winStride=(8, 8), padding=(8, 8), scale=1.05
                )
                count = len(rectangles)
            sample_time = start + timedelta(seconds=index * stride / fps)
            prior = apply_sample(
                prior, count=count, at=sample_time.isoformat(), confidence=0.0, mode="clip_inference"
            )
            samples.append(prior)
    finally:
        capture.release()
    if not samples:
        raise ValueError("The recording contains no decodable samples.")
    return {
        "mode": "clip_inference",
        "detector": "OpenCV HOG people detector",
        "elapsed_ms": round((perf_counter() - began) * 1000, 1),
        "vacancy_capability": "Positive detections protect service. Empty frames require separate evidence.",
        "samples": samples,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clip", type=Path)
    parser.add_argument("--started-at", required=True, help="Explicit replay start with UTC offset")
    parser.add_argument("--authorized", action="store_true", help="Confirm permission to process this file")
    parser.add_argument("--max-samples", type=int, default=20)
    args = parser.parse_args()
    try:
        result = analyze_clip(
            args.clip, started_at=args.started_at, authorized=args.authorized, max_samples=args.max_samples
        )
    except (RuntimeError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(result))


if __name__ == "__main__":
    main()
