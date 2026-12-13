# Gesture Controlled Video Player

A small Python project that uses a webcam to control a local video with hand gestures.

## Controls

| Gesture | Action |
| --- | --- |
| Raise index and middle fingers (2 fingers) | Play at normal speed (1x) |
| Raise index, middle, and ring fingers (3 fingers) | Play at 2x speed |
| Raise all 5 fingers | Pause |

Hold the gesture briefly for it to register. The app shows a small webcam preview so you can see what the hand tracker detects. The video loops when it reaches the end. Use 2 fingers to return to normal speed after using 2x.

## Requirements

- Python 3.10 or newer
- A webcam
- A local video file

Install packages listed in `requirements.txt` from the VS Code terminal:

```powershell
python -m venv .venv
```

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Run

```powershell
.\.venv\Scripts\python.exe video_player.py "C:\path\to\your\video.mp4"
```

If you have more than one webcam, select a camera number:

```powershell
.\.venv\Scripts\python.exe video_player.py "C:\path\to\your\video.mp4" --camera 1
```

Press **Q** or **Esc** to quit. Close other apps that may be using the webcam if it does not open.

## How it works

OpenCV reads the video and webcam frames. `cvzone` uses MediaPipe hand landmarks to recognize the finger pose. The app waits for a gesture to remain stable briefly, then plays at 1x or 2x speed, or pauses the local video.

At 2x speed, the player advances through video frames twice as fast by skipping intermediate frames. It accounts for elapsed time when webcam processing runs slowly, so playback can catch up instead of being limited to one video frame per webcam update.

## Project scope

This version focuses on simple local video playback controls. It does not add a VLC or HEVC-specific backend.

