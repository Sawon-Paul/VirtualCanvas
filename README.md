# Virtual Canvas

Draw in the air. A webcam follows your hand and paints where your index finger goes.

## Gestures

| Hand | What it does |
|---|---|
| Index finger up | Draw |
| Index and middle fingers up | Move without drawing, and pick a tool from the bar at the top |
| Thumb up, index and middle fingers down | Save a picture (at most one every 2 seconds) |
| All five fingers up | Clear the canvas |

The bar has three colours, brush size and an eraser. The thumb is read from one side only, so if saving or clearing doesn't respond, try your other hand.

## Run it

You need Python and a webcam. `main.py` uses MediaPipe's older `mp.solutions` API, so it needs a MediaPipe version that still includes it.

```
pip install opencv-python mediapipe numpy
python main.py
```

Press `q` to quit. If the wrong camera opens, change `cv2.VideoCapture(0)` to `1` in `main.py`.

`index.html` is a browser version that loads MediaPipe from the web.

## Built with

Python, OpenCV, MediaPipe Hands, NumPy
