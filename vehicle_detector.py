"""CPU vehicle detection with the original YOLOX 0.1.1rc0 ONNX exports."""
from pathlib import Path

import cv2
import numpy as np

MODELS = {'yolox_nano', 'yolox_tiny'}
VEHICLES = {2: 'Car', 3: 'Motorcycle', 5: 'Bus', 7: 'Truck'}  # COCO indices
SIZE = 416
GRID = np.concatenate([np.indices((SIZE//s, SIZE//s))[::-1].reshape(2, -1).T for s in (8, 16, 32)])
STRIDE = np.concatenate([np.full((SIZE//s)**2, s) for s in (8, 16, 32)])[:, None]


class VehicleDetector:
    def __init__(self, model):
        if model not in MODELS:
            raise ValueError('Unknown YOLOX variant')
        self.net = cv2.dnn.readNetFromONNX(str(Path(__file__).parent / 'models' / (model + '.onnx')))

    def detect(self, frame):
        h, w = frame.shape[:2]
        scale = SIZE / max(h, w)
        rw, rh = max(1, int(w*scale)), max(1, int(h*scale))
        padded = np.full((SIZE, SIZE, 3), 114, np.uint8)
        padded[:rh, :rw] = cv2.resize(frame, (rw, rh))
        # The Nano/Tiny exports expect raw 0-255 BGR and upper-left letterboxing.
        self.net.setInput(cv2.dnn.blobFromImage(padded))
        rows = self.net.forward()[0]
        classes = rows[:, 5:].argmax(axis=1)
        scores = rows[:, 4] * rows[np.arange(len(rows)), 5 + classes]
        keep = (scores >= .25) & np.isin(classes, list(VEHICLES))
        centers = (rows[keep, :2] + GRID[keep]) * STRIDE[keep] / scale
        sizes = np.exp(rows[keep, 2:4]) * STRIDE[keep] / scale
        lo = np.clip(np.floor(centers - sizes/2), 0, [w, h]).astype(int)
        hi = np.clip(np.ceil(centers + sizes/2), 0, [w, h]).astype(int)
        valid = np.all(hi-lo >= 2, axis=1)
        boxes = np.column_stack((lo, hi-lo))[valid].tolist()
        if not boxes:
            return [], []
        indices = cv2.dnn.NMSBoxes(boxes, scores[keep][valid].tolist(), .25, .45)
        ids = classes[keep][valid]
        return [boxes[i] for i in np.ravel(indices)], [VEHICLES[ids[i]] for i in np.ravel(indices)]
