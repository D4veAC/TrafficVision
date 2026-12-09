"""Single-workstation dashboard for tracking one object through a video."""
import base64
import binascii
import math
import os
import threading
import time
from pathlib import Path
from urllib.parse import urlsplit

import cv2
import numpy as np
from flask import Flask, Response, jsonify, render_template, request

from motion_pipeline import MotionPipeline
from vehicle_detector import MODELS

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 2_000_000
CLIPS = {p.stem: p for p in (Path(__file__).parent / 'data').glob('traffic_*.mp4')}
BROWSER = {'browser_webcam', 'local_video'}
PUBLIC_CAMERAS = {
    'Indonesia / Bandung': ('ATCS Dishub Kota Bandung', 'https://atcs-dishub.bandung.go.id/', [
        ('bdg_gedebage', 'Gedebage (arah barat)', 'https://atcs-dishub.bandung.go.id:1990/GedeBar/index.m3u8'),
        ('bdg_samsat', 'Soekarno Hatta - Ibrahim Adjie', 'https://atcs-dishub.bandung.go.id:1990/Samsat/index.m3u8'),
        ('bdg_buahbatu', 'Soekarno Hatta - Buah Batu', 'https://atcs-dishub.bandung.go.id:1990/Buahbatu/index.m3u8'),
    ]),
    'Indonesia / Semarang': ('Dishub Kota Semarang - PantauSemar', 'https://pantausemar.semarangkota.go.id/', [
        ('smg_kyaisaleh', 'Kyai Saleh', 'https://livepantau.semarangkota.go.id/e56031eb-9a3c-4e21-80dc-611acf97828e/index.m3u8'),
        ('smg_thamrin', 'Thamrin - Pandanaran (360)', 'https://livepantau.semarangkota.go.id/b764939d-d4d5-4f2a-9dd4-10977ab894ac/index.m3u8'),
        ('smg_mangunsarkoro', 'Ki Mangun Sarkoro', 'https://livepantau.semarangkota.go.id/d5b18bf3-5790-4000-aafb-13f81c696275/index.m3u8'),
        ('smg_milo', 'Milo', 'https://livepantau.semarangkota.go.id/ebd1c768-2bc3-4fe4-ab53-f7ca581be26f/index.m3u8'),
        ('smg_kalibanteng', 'Kalibanteng', 'https://livepantau.semarangkota.go.id/84c11d7d-2ff6-41cb-b0ae-6becdb560d76/index.m3u8'),
    ]),
    'USA / Minnesota': ('Minnesota Department of Transportation (511)', 'https://511mn.org/', [
        (f'mndot_{n}', f'Minnesota DOT / C{n}', f'https://video.dot.state.mn.us/public/C{n}.stream/playlist.m3u8')
        for n in (9181, 30500)
    ]),
}
CAMERAS = {key: url for _, _, cameras in PUBLIC_CAMERAS.values() for key, _, url in cameras}
configured = os.environ.get('TRAFFIC_CCTV_URL', '').strip()
if configured:
    parsed = urlsplit(configured)
    if parsed.scheme not in ('https', 'http', 'rtsp', 'rtsps') or not parsed.hostname:
        raise ValueError('TRAFFIC_CCTV_URL must be an HTTP(S) or RTSP(S) video stream URL.')
    CAMERAS['configured_cctv'] = configured


class TrackerState:
    def __init__(self):
        self.lock = threading.Lock()
        self.cap = None
        self.revision = 0
        self.algorithm = 'objects'
        self.camera_detector = 'yolox_tiny'
        self.open('traffic_multi_object')  # The browser explicitly opens the live feed on entry.

    def open(self, source):
        if self.cap is not None:
            self.cap.release()
        self.revision += 1
        self.jpg = None
        self.connection = 'connecting' if source in CAMERAS else 'ready' 
        self.source = source
        self.cap = (cv2.VideoCapture(str(CLIPS[source])) if source in CLIPS else
                    cv2.VideoCapture(0) if source == 'webcam' else None)
        fps = self.cap.get(cv2.CAP_PROP_FPS) if self.cap and self.cap.isOpened() else 0
        self.pipeline = MotionPipeline(method=self.algorithm, fps=fps or 30.,
                                       mode='traffic' if source in CLIPS else 'uncalibrated')
        if source in CAMERAS:
            self.pipeline.set_detector(self.camera_detector)
        self.pipeline.tripwire_y = 360 if source in CLIPS else 240
        self.last_clock = None
        self.metrics = {'fps': 0, 'latency_ms': 0, 'speed': 0, 'active_objects': 0}
        self.frame_no = 0
        self.width, self.height = 800, 500
        if source in CAMERAS:
            threading.Thread(target=self.live_camera, args=(self.revision, CAMERAS[source]), daemon=True).start()

    def live_camera(self, revision, url):
        while revision == self.revision:
            cap = cv2.VideoCapture(url, cv2.CAP_FFMPEG, [cv2.CAP_PROP_OPEN_TIMEOUT_MSEC, 9000,
                                                        cv2.CAP_PROP_READ_TIMEOUT_MSEC, 6000])
            try:
                fps = cap.get(cv2.CAP_PROP_FPS)
                fps = fps if 1 <= fps <= 120 else 30
                deadline = time.monotonic()
                while revision == self.revision and cap.isOpened():
                    ok, frame = cap.read()
                    if not ok:
                        break
                    with self.lock:
                        if revision != self.revision:
                            return
                        if self.frame_no == 0:
                            self.pipeline.tripwire_y = frame.shape[0] // 2
                        self.connection = 'live'
                        self.jpg = self.encode(frame, clock=None, dt=1/fps)
                    deadline = max(time.monotonic(), deadline + 1/fps)
                    time.sleep(max(0, deadline-time.monotonic()))
            except cv2.error:
                pass  # Reconnect after a malformed frame or decoder error.
            finally:
                cap.release()
            with self.lock:
                if revision != self.revision:
                    return
                self.connection = 'reconnecting'
                self.jpg = None
                self.pipeline.active_objects.clear()
                self.pipeline.prev_gray = self.pipeline.prev_pts = None
                self.pipeline.reset_background()
            time.sleep(3)

    def status(self):
        return dict(self.metrics, **self.pipeline.observation(), frame=self.frame_no,
                    detector=self.pipeline.detector, connection=self.connection, revision=self.revision, source=self.source, algorithm=self.algorithm,
                    tripwire_y=self.pipeline.tripwire_y, height=self.height, width=self.width,
                    vehicle_count=self.pipeline.vehicle_count,
                    unit='km/h' if self.source in CLIPS else 'px/s')

    def encode(self, frame, clock=None, dt=None):
        if clock is not None and self.last_clock is not None:
            dt = clock-self.last_clock
        self.last_clock = clock
        res = self.pipeline.process_frame(frame, dt_seconds=dt, dashboard=True)
        self.frame_no += 1
        for event in self.pipeline.events:
            if 'at' not in event:
                event['at'] = (time.strftime('%H:%M:%S UTC', time.gmtime()) if self.source in CAMERAS or self.source.endswith('webcam')
                               else f'{clock if clock is not None else (self.frame_no-1)/self.pipeline.fps:.1f}s')
        self.height, self.width = frame.shape[:2]
        self.metrics = dict(fps=round(res['fps'], 1), latency_ms=round(res['elapsed_ms'], 1),
                            speed=round(res['mean_speed'], 1), active_objects=res['active_objects_count'])
        ok, jpg = cv2.imencode('.jpg', res['vis_frame'], [cv2.IMWRITE_JPEG_QUALITY, 82])
        if not ok:
            raise RuntimeError('Frame encoding failed')
        return jpg.tobytes()

    def read(self):
        if self.cap is None or not self.cap.isOpened():
            return None
        ok, frame = self.cap.read()
        return self.encode(frame, time.monotonic() if self.source == 'webcam' else None) if ok else None


state = TrackerState()


def payload():
    value = request.get_json(silent=True)
    return value if isinstance(value, dict) else {}


def error(text, code=400):
    return jsonify(error=text), code


def picture(jpg):
    return jsonify(metrics=state.status(), annotated_frame='data:image/jpeg;base64,' + base64.b64encode(jpg).decode('ascii'))


@app.get('/')
def index():
    return render_template('index.html', camera_groups=PUBLIC_CAMERAS, configured=bool(configured))


@app.get('/api/status')
def status():
    with state.lock:
        return jsonify(state.status())


@app.post('/api/set_source')
def source():
    src = payload().get('source')
    if not isinstance(src, str) or src not in (*CLIPS, *BROWSER, *CAMERAS, 'webcam'):
        return error('Unknown video source.')
    with state.lock:
        state.open(src)
        if state.cap is not None and not state.cap.isOpened():
            return error('Could not open that source. Choose another camera or video.', 503)
        return jsonify(state.status())


@app.post('/api/target')
def target():
    data = payload()
    i = data.get('id')
    if 'id' not in data or (i is not None and (type(i) is not int or i < 1)):
        return error('Select a visible object ID.')
    with state.lock:
        if data.get('revision') != state.revision or not state.pipeline.set_lock(i):
            return error('That object is no longer visible in this source.', 409)
        return jsonify(state.status())


@app.post('/api/set_detector')
def detector():
    data = payload()
    name = data.get('detector')
    if not isinstance(name, str) or name not in (*MODELS, 'mog2'):
        return error('Unknown detector.')
    with state.lock:
        if data.get('revision') != state.revision:
            return error('The source changed. Select the detector again.', 409)
        try:
            state.pipeline.set_detector(name)
        except (cv2.error, OSError):
            return error('Cannot load the selected ONNX model. Check the models folder.', 503)
        if state.source in CAMERAS:
            state.camera_detector = name
            state.jpg = None
        return jsonify(state.status())


@app.post('/api/set_algorithm')
def algorithm():
    algo = payload().get('algorithm')
    if algo not in ('objects', 'sparse', 'dense'):
        return error('Unknown flow algorithm.')
    with state.lock:
        state.algorithm = state.pipeline.method = algo
        state.pipeline.prev_pts = None
        return jsonify(state.status())


@app.post('/api/set_tripwire')
def tripwire():
    y = payload().get('tripwire_y')
    with state.lock:
        if type(y) is not int or not 0 <= y < state.height:
            return error('Choose a line within the video frame.')
        for obj in state.pipeline.active_objects.values():
            obj["side"] = 0
        state.pipeline.tripwire_y = y
        return jsonify(state.status())


@app.post('/api/reset_counter')
def reset():
    with state.lock:
        state.pipeline.vehicle_count = 0
        state.pipeline.events.clear()
        return jsonify(state.status())


@app.get('/api/frame')
def frame():
    with state.lock:
        if request.args.get('revision', type=int) != state.revision:
            return error('Source changed. Reopen the source to continue.', 409)
        if state.source in CAMERAS:
            return picture(state.jpg) if state.jpg else jsonify(waiting=True, metrics=state.status())
        jpg = state.read()
        if jpg is not None:
            return picture(jpg)
        if state.source in CLIPS and state.frame_no:
            return jsonify(ended=True)
        return error('No camera frames available. Choose another source.', 503)


@app.post('/api/process_browser_frame')
def browser_frame():
    data = payload()
    image, clock = data.get('image'), data.get('time')
    if not isinstance(image, str) or type(clock) not in (float, int) or not math.isfinite(clock):
        return error('Invalid video frame or timestamp.')
    try:
        raw = base64.b64decode(image.split(',')[-1], validate=True)
        # The dashboard sends 800 x 500 or smaller JPEGs. Check dimensions before decode.
        if not raw.startswith(b'\xff\xd8') or len(raw) > 1_000_000:
            return error('Expected a video frame in JPEG format.')
        decoded = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_REDUCED_COLOR_8)
        if decoded is None or max(decoded.shape[:2]) > 100:
            return error('Invalid video frame dimensions.')
        image = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
    except (ValueError, binascii.Error, cv2.error):
        return error('Invalid video frame.')
    if image is None:
        return error('Invalid video frame.')
    with state.lock:
        if state.source not in BROWSER or data.get('revision') != state.revision:
            return error('Source changed. Reopen the source to continue.', 409)
        if state.last_clock is not None and clock <= state.last_clock:
            return error('Out-of-order video frame.', 409)
        if state.frame_no == 0 and state.pipeline.tripwire_y >= image.shape[0]:
            state.pipeline.tripwire_y = image.shape[0] // 2
        return picture(state.encode(image, clock))


@app.get('/video_feed')
def video_feed():
    # Compatibility stream for direct MJPEG viewers.
    revision = state.revision
    def frames():
        while True:
            with state.lock:
                jpg = (state.jpg if state.source in CAMERAS else state.read()) if revision == state.revision else None
            if jpg is None:
                break
            yield b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + jpg + b'\r\n'
            time.sleep(1/30)
    return Response(frames(), mimetype='multipart/x-mixed-replace; boundary=frame')


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, threaded=True)
