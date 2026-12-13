"""Play or pause a local video using simple hand gestures."""

from __future__ import annotations

import argparse
import time
from pathlib import Path

import cv2
from cvzone.HandTrackingModule import HandDetector


def classify_gesture(fingers: list[int]) -> str | None:
    """Classify 2 fingers as normal play, 3 as 2x play, and 5 as pause."""
    if len(fingers) < 5:
        return None
    if fingers == [1, 1, 1, 1, 1]:
        return "PAUSE"
    if fingers[1:5] == [1, 1, 1, 0]:
        return "PLAY_2X"
    if fingers[1:5] == [1, 1, 0, 0]:
        return "PLAY"
    return None


def main() -> None:
    parser = argparse.ArgumentParser(description="Control a local video with hand gestures")
    parser.add_argument("video", help="Path to a video file")
    parser.add_argument("--camera", type=int, default=0, help="Webcam device number (default: 0)")
    args = parser.parse_args()

    video_path = Path(args.video).expanduser()
    if not video_path.is_file():
        raise SystemExit(f"Video file not found: {video_path}")

    video = cv2.VideoCapture(str(video_path))
    if not video.isOpened():
        raise SystemExit(f"Couldn't open video file: {video_path}")
    camera = cv2.VideoCapture(args.camera)
    if not camera.isOpened():
        video.release()
        raise SystemExit("Couldn't open webcam. Close other camera apps or try --camera 1.")

    ok, video_frame = video.read()
    if not ok:
        video.release()
        camera.release()
        raise SystemExit("Couldn't read the first frame of the video.")

    video_fps = float(video.get(cv2.CAP_PROP_FPS))
    if not 1.0 <= video_fps <= 120.0:
        video_fps = 30.0
    playback_speed = 1.0
    frame_interval = 1.0 / video_fps
    next_video_frame_at = time.monotonic()

    detector = HandDetector(detectionCon=0.7, maxHands=1)
    playing = True
    candidate: str | None = None
    candidate_since = 0.0
    applied_gesture: str | None = None
    gesture_hold_seconds = 0.35

    print("Show 2 fingers for normal play, 3 fingers for 2x, or all 5 fingers to pause.")
    print("Hold the gesture briefly. Press Q or Esc to quit.")

    try:
        while True:
            camera_ok, camera_frame = camera.read()
            if not camera_ok:
                print("Couldn't read a webcam frame.")
                break
            camera_frame = cv2.flip(camera_frame, 1)
            hands, camera_frame = detector.findHands(camera_frame, draw=True, flipType=False)

            gesture = None
            if hands:
                gesture = classify_gesture(detector.fingersUp(hands[0]))

            now = time.monotonic()
            if gesture != candidate:
                candidate = gesture
                candidate_since = now
                if gesture is None:
                    applied_gesture = None
            elif gesture and gesture != applied_gesture and now - candidate_since >= gesture_hold_seconds:
                playing = gesture in ("PLAY", "PLAY_2X")
                playback_speed = 2.0 if gesture == "PLAY_2X" else playback_speed
                if gesture == "PLAY":
                    playback_speed = 1.0
                applied_gesture = gesture
                if playing:
                    next_video_frame_at = now

            if playing and now >= next_video_frame_at:
                # Keep the video clock at its original frame rate. At 2x,
                # skip every other frame. Catch up if webcam processing is slow.
                elapsed_ticks = 1 + int((now - next_video_frame_at) / frame_interval)
                frames_to_advance = elapsed_ticks * int(playback_speed)
                for _ in range(frames_to_advance):
                    ok, next_frame = video.read()
                    if not ok:
                        # Loop the video when it reaches the end.
                        video.set(cv2.CAP_PROP_POS_FRAMES, 0)
                        ok, next_frame = video.read()
                    if ok:
                        video_frame = next_frame
                next_video_frame_at += elapsed_ticks * frame_interval

            display = video_frame.copy()
            status = f"PLAYING {playback_speed:g}x" if playing else "PAUSED"
            status_color = (60, 220, 80) if playing else (40, 180, 255)
            cv2.rectangle(display, (8, 8), (display.shape[1] - 8, 86), (25, 25, 25), -1)
            cv2.putText(display, status, (20, 39), cv2.FONT_HERSHEY_SIMPLEX,
                        0.85, status_color, 2, cv2.LINE_AA)
            cv2.putText(display, "2: normal speed   |   3: 2x speed   |   5: pause   |   Q: quit",
                        (20, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 2, cv2.LINE_AA)

            # Show a small webcam preview so the detected gesture is visible.
            preview_w = min(240, max(120, display.shape[1] // 4))
            preview_h = int(camera_frame.shape[0] * preview_w / camera_frame.shape[1])
            preview = cv2.resize(camera_frame, (preview_w, preview_h), interpolation=cv2.INTER_AREA)
            margin = 14
            x1 = max(0, display.shape[1] - preview_w - margin)
            y1 = max(96, display.shape[0] - preview_h - margin)
            x2, y2 = min(display.shape[1], x1 + preview_w), min(display.shape[0], y1 + preview_h)
            preview = preview[:y2 - y1, :x2 - x1]
            display[y1:y2, x1:x2] = preview
            cv2.rectangle(display, (x1, y1), (x2 - 1, y2 - 1), (255, 255, 255), 2)

            cv2.imshow("Hand Gesture Video Player", display)
            key = cv2.waitKey(1) & 0xFF
            if key in (ord("q"), 27):
                break
    finally:
        video.release()
        camera.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()

