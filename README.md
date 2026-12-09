# Traffic crossing monitor

Observe a public traffic camera, lock one moving object and check whether it crosses a counting line. The Flask dashboard opens on the public Gedebage traffic camera in Bandung, Indonesia. The numbered boxes come from the selected detector on incoming video; they are not annotations supplied by the camera.

## Run

From the folder containing `server.py`, use a Python environment with `Flask`, `numpy`, and `opencv-python` (FFmpeg support). Then:

```powershell
python -m pip install Flask numpy opencv-python
python server.py
```

Open `http://127.0.0.1:5000`. If that port is occupied, use `python -m flask --app server run --port 5051` and open that port instead. The dashboard is a single local observation station: viewers share its camera, lock and count. `app.py` remains the separate Streamlit benchmark interface.

## Observe a passage

1. Choose a city under **Video source**. [ATCS Dishub Kota Bandung](https://atcs-dishub.bandung.go.id/) supplies Gedebage (west approach), Soekarno Hatta - Ibrahim Adjie and Soekarno Hatta - Buah Batu. [PantauSemar](https://pantausemar.semarangkota.go.id/) supplies Kyai Saleh, Thamrin - Pandanaran, Ki Mangun Sarkoro, Milo and Kalibanteng. [Minnesota 511](https://511mn.org/) cameras C9181 and C30500 remain available. Network streams can be delayed or temporarily offline; the dashboard retries and labels interruptions. It never substitutes a demo for a failed feed.
2. Put the counting line across the part of the road you want to observe. Click a box or tab to an object ID and press Enter. The amber outline follows that ID; its speed and passage status appear under **Object lock**. Release it to choose another.
3. The passage log records the first crossing by each tracked ID, in either direction, whether selected or not. Live timestamps are the local application's observation time in UTC, not the camera's capture time. The log retains the six most recent events. Reopening a source starts a new observation session.

Cameras without road calibration show **px/s**, not road speed. The five **Demo** inputs are generated animations with their own calibration; these pause for selection and can display estimated km/h. You can also open your own video file or webcam. Frames from these inputs are processed on the local server.

To use your own CCTV server, set `TRAFFIC_CCTV_URL` to its authorized HTTP(S) HLS/MJPEG or RTSP(S) video endpoint before starting the app. Choose **Configured CCTV stream** in the source menu. Supply the media endpoint, not a webpage or a periodic JPEG snapshot. Configured URLs stay server-side. The included public camera streams are publicly accessible; this project makes no claim to an open license for their footage.

For example, if an open-source [MediaMTX](https://github.com/bluenviron/mediamtx) server already publishes a camera at the `road` path on this machine:

```powershell
$env:TRAFFIC_CCTV_URL = 'rtsp://127.0.0.1:8554/road'
python server.py
```

The MOG2 detector on uncalibrated video uses color and a brightness correction to retain small objects in shade. Only observed positions on opposite sides can confirm a passage; predicted positions during brief gaps do not count. The detector assumes a fixed camera. Shadows, camera pans and overlapping objects may produce false detections or split a track. The tracker bridges short gaps, then marks the selected ID lost; it does not intentionally transfer the lock to a new ID. MOG2 tracks motion without classifying vehicles.

Run `python check_tracking.py` for the offline crossing and lock checks.

## Neural vehicle detection

In **Detection settings > Detector**, select YOLOX-Tiny (default for CCTV), YOLOX-Nano (lighter), or MOG2 (motion only). Demos, files and webcams start in MOG2. The optical flow overlay is independent. Switching detector clears the lock and starts a new count. Photos and real footage suit the pretrained models better than the drawn demo cars.

Both neural networks run locally on the CPU with OpenCV DNN. The four vehicle classes are car, motorcycle, bus and truck. Boxes, locked targets and passage events show the track's most frequent predicted class. The model input is 416 x 416, with a score threshold of 0.25. Small or blurred vehicles can be missed or mislabeled.

Bundled weights: [YOLOX upstream ONNX model zoo](https://github.com/Megvii-BaseDetection/YOLOX/tree/main/demo/ONNXRuntime), release 0.1.1rc0. Upstream license: models/LICENSE-YOLOX.txt. No download at runtime.

On the same 200 consecutive frames from Milo (Semarang), Nano showed one or more vehicles in 10 frames (median processing 14.1 ms/frame); Tiny in 160 (23.5 ms/frame). MOG2 found moving objects in 199 (3.8 ms/frame). Neither YOLO variant logged a crossing at the center line on this clip. These are coverage and timing measurements, not accuracy scores.
