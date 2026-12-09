"""
motion_pipeline.py
Core Classical Computer Vision Motion Tracking, Optical Flow & Speed Estimation Pipeline.
Features:
- Method A: Sparse Lucas-Kanade Optical Flow (Shi-Tomasi Corners + calcOpticalFlowPyrLK)
- Method B: Dense Gunnar Farneback Optical Flow (calcOpticalFlowFarneback + HSV Vector Field)
- Foreground Motion Detection (MOG2 Background Subtraction & Temporal Differencing)
- Planar Homography Calibration: Maps pixel motion (u, v) -> Real-World metric speed (km/h or cm/s)
- Object Centroid Tracking & Trajectory History Trails
- Virtual Tripwire Line-Crossing Counter
"""

import time
import numpy as np
import cv2

from vehicle_detector import VehicleDetector

# Lift shaded road detail for detection only; the displayed image stays untouched.
STREET_LUT = np.uint8(255 * (np.arange(256) / 255.) ** .55)

class MotionPipeline:
    def __init__(self, method="sparse", use_mog2=True, 
                 road_quad=None, world_dims_m=(35.0, 7.5), fps=30.0, mode="traffic"):
        """
        method: 'sparse' (Lucas-Kanade) or 'dense' (Farneback)
        mode: 'traffic' (km/h road homography) or 'webcam' (cm/s desktop tracker)
        """
        self.method = method.lower()
        self.use_mog2 = use_mog2
        self.fps = fps
        self.mode = mode

        # Background Subtractor
        self.reset_background()

        # Planar Homography setup
        if road_quad is None:
            # Default road perspective quad: [TL, TR, BR, BL]
            self.road_quad = np.float32([[340, 200], [460, 200], [640, 460], [160, 460]])
        else:
            self.road_quad = np.float32(road_quad)

        self.world_length_m = float(world_dims_m[0])
        self.world_width_m = float(world_dims_m[1])

        # Destination rectangle in real-world metric space
        dst_metric = np.float32([
            [0, 0],
            [self.world_width_m, 0],
            [self.world_width_m, self.world_length_m],
            [0, self.world_length_m]
        ])
        self.H_metric = cv2.getPerspectiveTransform(self.road_quad, dst_metric)

        # Tracking state
        self.prev_gray = None
        self.prev_pts = None # For Lucas-Kanade
        self.tracks = []     # List of points history
        self.track_len = 15
        self.vehicle_count = 0
        self.tripwire_y = 380 # Default tripwire vertical position
        self.active_objects = {} # id -> {'centroid': (x, y), 'speed': v, 'prev_y': y}
        self.next_obj_id = 1
        self.events = []
        self.max_missed = max(5, min(15, round(fps * .4))) if mode == "uncalibrated" else 5
        self.detector = "mog2"
        self.network = None
        self.locked_id = None
        self.lock_crossed = False

    def set_detector(self, name):
        if name == self.detector:
            return
        # Load and validate the new net before changing the running observation.
        network = None if name == 'mog2' else VehicleDetector(name)
        if network is not None:
            network.detect(np.zeros((32, 32, 3), np.uint8))
        self.detector, self.network = name, network
        self.set_lock(None)
        self.active_objects.clear()
        self.vehicle_count = 0
        self.events.clear()
        self.prev_gray = self.prev_pts = None
        self.reset_background()

    def reset_background(self):
        street = self.mode == "uncalibrated"
        self.bg_subtractor = (cv2.createBackgroundSubtractorMOG2(history=200, varThreshold=16 if street else 25,
                                                                 detectShadows=not street) if self.use_mog2 else None)

    def set_lock(self, obj_id):
        if obj_id is not None and (obj_id not in self.active_objects or self.active_objects[obj_id]["missed"]):
            return False
        self.locked_id = obj_id
        self.lock_crossed = bool(obj_id is not None and self.active_objects[obj_id]["crossed"])
        return True

    def observation(self):
        objects = [{"id": i, "box": o["box"], "label": o.get("label")} for i, o in self.active_objects.items() if not o["missed"]]
        obj = self.active_objects.get(self.locked_id)
        status = "none" if self.locked_id is None else "lost" if obj is None else "searching" if obj["missed"] else "locked"
        return {"objects": objects, "target": {"id": self.locked_id, "state": status,
                "speed": round(float(obj["speed"]), 1) if status == "locked" and len(obj["history"]) > 1 else None,
                "crossed": self.lock_crossed}, "events": list(self.events)}

    def _associate(self, boxes, frame, dt, labels=None):
        # Predict the center across short gaps; color helps separate passing objects.
        detections = []
        for x, y, w, h in boxes:
            center = (x + w // 2, y + h // 2)
            color = np.asarray(cv2.mean(frame[y+h//4:y+h-h//4, x+w//4:x+w-w//4])[:3])
            detections.append((center, color))
        candidates = []
        for i, obj in self.active_objects.items():
            gap = obj["missed"] + 1
            px, py = obj["centroid"]
            vx, vy = obj["velocity"]
            for j, ((cx, cy), color) in enumerate(detections):
                w, h = boxes[j][2:]
                ow, oh = obj["box"][2:]
                distance = np.hypot(cx - px - vx * gap, cy - py - vy * gap)
                difference = color - obj["color"]
                # Entering shade changes brightness more than it changes hue.
                tint = np.linalg.norm(difference - difference.mean()) + .35*abs(difference.mean())
                if distance <= min(65, max(18, max(ow, oh) * .7) + 3 * obj["missed"]) and tint < 85 and .35 < w*h/(ow*oh) < 2.8:
                    candidates.append((distance + .35*tint, i, j))
        assigned, used = {}, set()
        for _, i, j in sorted(candidates):
            if i not in used and j not in assigned:
                assigned[j] = i
                used.add(i)
        tracks = {}
        for j, (center, color) in enumerate(detections):
            i = assigned.get(j)
            if i is None:
                i = self.next_obj_id
                self.next_obj_id += 1
                obj = {"history": [], "velocity": (0, 0), "speed": 0., "crossed": False, "side": 0}
            else:
                obj = self.active_objects[i]
                gap = obj["missed"] + 1
                px, py = obj["centroid"]
                cx, cy = center
                obj["velocity"] = tuple(.55*old + .45*new for old,new in zip(obj["velocity"], ((cx-px)/gap, (cy-py)/gap)))
                speed = self.estimate_speed((px, py), center, dt * gap)
                obj["speed"] = .6*obj["speed"] + .4*speed if obj["speed"] else speed
            if labels is not None:
                votes = obj.setdefault("votes", {})
                label = labels[j]
                votes[label] = votes.get(label, 0) + 1
                obj["label"] = max(votes, key=votes.get)
            # Remember the last side outside a three-pixel dead band (ignore line jitter).
            offset = center[1] - self.tripwire_y
            side = (1 if offset > 0 else -1) if abs(offset) >= 3 else 0
            # Keep the approach side until the track has enough observations.
            confirmed = self.mode != "uncalibrated" or len(obj["history"]) >= 3
            if side and (obj["side"] != -side or confirmed):
                if obj["side"] == -side and not obj["crossed"]:
                    self.vehicle_count += 1
                    obj["crossed"] = True
                    self.events = ([{"id": i, "label": obj.get("label"), "direction": "down" if side == 1 else "up"}] + self.events)[:6]
                obj["side"] = side
            obj.update(centroid=center, box=boxes[j], color=color, missed=0,
                       history=(obj["history"] + [center])[-self.track_len:])
            tracks[i] = obj
        # A gap can preserve identity; only an observed center can confirm a crossing.
        for i, obj in self.active_objects.items():
            if i not in tracks and obj["missed"] < self.max_missed:
                obj["missed"] += 1
                tracks[i] = obj
        self.active_objects = tracks
        if self.locked_id in tracks:
            self.lock_crossed = tracks[self.locked_id]["crossed"]

    def update_road_quad(self, new_quad):
        """Updates the calibration quadrilateral and recomputes the homography matrix."""
        self.road_quad = np.float32(new_quad)
        dst_metric = np.float32([
            [0, 0],
            [self.world_width_m, 0],
            [self.world_width_m, self.world_length_m],
            [0, self.world_length_m]
        ])
        self.H_metric = cv2.getPerspectiveTransform(self.road_quad, dst_metric)

    def pixel_to_world(self, px, py):
        """Transforms image pixel coordinates (px, py) to world coordinates (X, Y) in meters."""
        pt = np.array([[[px, py]]], dtype=np.float32)
        world_pt = cv2.perspectiveTransform(pt, self.H_metric)
        return world_pt[0][0][0], world_pt[0][0][1]

    def estimate_speed(self, p1, p2, dt_seconds):
        """Computes speed from displacement between p1 and p2 over dt_seconds."""
        if dt_seconds <= 0:
            return 0.0

        if self.mode == "traffic":
            # Real-world metric transform
            X1, Y1 = self.pixel_to_world(p1[0], p1[1])
            X2, Y2 = self.pixel_to_world(p2[0], p2[1])
            dist_meters = np.sqrt((X2 - X1)**2 + (Y2 - Y1)**2)
            speed_kmh = (dist_meters / dt_seconds) * 3.6
            return min(180.0, speed_kmh) # Clamp outliers
        else:
            if self.mode == "uncalibrated":
                return float(np.hypot(p2[0]-p1[0], p2[1]-p1[1]) / dt_seconds)
            # Desktop webcam mode: centimeters per second (assuming 1 px ~ 0.08 cm)
            px_dist = np.sqrt((p2[0] - p1[0])**2 + (p2[1] - p1[1])**2)
            cm_dist = px_dist * 0.08
            speed_cms = cm_dist / dt_seconds
            return speed_cms

    def process_frame(self, frame_bgr, dt_seconds=None, dashboard=False):
        """
        Executes end-to-end motion detection, optical flow, speed estimation,
        and tripwire counting on the incoming frame.
        """
        start_time = time.perf_counter()
        h, w = frame_bgr.shape[:2]
        gray = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2GRAY)
        gray_smooth = cv2.GaussianBlur(gray, (5, 5), 1.0)

        # Output canvas
        vis_frame = frame_bgr.copy()
        dense_flow_vis = None
        speed_estimates = []

        labels = None
        if self.network is not None:
            detected_boxes, labels = self.network.detect(frame_bgr)
            fg_clean = np.zeros_like(gray)
            for x, y, bw, bh in detected_boxes:
                fg_clean[y:y+bh, x:x+bw] = 255
        else:
            # 1. Foreground Motion Extraction (MOG2)
            if self.use_mog2:
                street = self.mode == "uncalibrated"
                fg_mask = self.bg_subtractor.apply(cv2.LUT(frame_bgr, STREET_LUT) if street else gray_smooth)
                # Remove shadows (MOG2 sets shadow pixels to 127)
                _, fg_clean = cv2.threshold(fg_mask, 200, 255, cv2.THRESH_BINARY)
                k = 3 if street else 5
                kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (k, k))
                fg_clean = cv2.morphologyEx(fg_clean, cv2.MORPH_OPEN, kernel, iterations=1)
                if street:
                    # Join parts of one silhouette before assigning IDs and counting it.
                    close = cv2.getStructuringElement(cv2.MORPH_RECT, (7, 7))
                    fg_clean = cv2.morphologyEx(fg_clean, cv2.MORPH_CLOSE, close)
                fg_clean = cv2.dilate(fg_clean, kernel, iterations=1 if street else 2)
            else:
                if self.prev_gray is not None:
                    diff = cv2.absdiff(gray_smooth, self.prev_gray)
                    _, fg_clean = cv2.threshold(diff, 25, 255, cv2.THRESH_BINARY)
                else:
                    fg_clean = np.zeros_like(gray)

            # Find moving object bounding boxes
            contours, _ = cv2.findContours(fg_clean, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            detected_boxes = []
            min_area = max(14, w*h*.00023) if self.mode == "uncalibrated" else 300 if self.mode == "traffic" else 400

            for cnt in contours:
                if min_area < cv2.contourArea(cnt) < .8 * w * h:
                    bx, by, bw, bh = cv2.boundingRect(cnt)
                    detected_boxes.append((bx, by, bw, bh))

        # 2. Optical Flow Execution
        dt = dt_seconds if dt_seconds is not None else 1.0 / self.fps

        if self.prev_gray is not None and self.prev_gray.shape != gray_smooth.shape:
            self.prev_gray = None
            self.prev_pts = None

        if self.prev_gray is not None:
            if self.method == "sparse":
                # Method A: Sparse Lucas-Kanade Optical Flow
                if self.prev_pts is None or len(self.prev_pts) < 15:
                    # Detect new Shi-Tomasi corners in moving foreground
                    mask_corners = fg_clean if np.sum(fg_clean) > 0 else None
                    new_pts = cv2.goodFeaturesToTrack(self.prev_gray, maxCorners=100, qualityLevel=0.03,
                                                      minDistance=10, mask=mask_corners)
                    if new_pts is not None:
                        self.prev_pts = new_pts

                if self.prev_pts is not None and len(self.prev_pts) > 0:
                    curr_pts, status, err = cv2.calcOpticalFlowPyrLK(
                        self.prev_gray, gray_smooth, self.prev_pts, None,
                        winSize=(19, 19), maxLevel=2,
                        criteria=(cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 10, 0.03)
                    )

                    if curr_pts is not None and status is not None:
                        good_curr = curr_pts[status.ravel() == 1]
                        good_prev = self.prev_pts[status.ravel() == 1]

                        # Draw sparse motion vectors
                        for (c_pt, p_pt) in zip(good_curr, good_prev):
                            c_arr = c_pt.ravel()
                            p_arr = p_pt.ravel()
                            cx, cy = int(c_arr[0]), int(c_arr[1])
                            px, py = int(p_arr[0]), int(p_arr[1])
                            cv2.line(vis_frame, (px, py), (cx, cy), (0, 255, 255), 2, cv2.LINE_AA)
                            cv2.circle(vis_frame, (cx, cy), 3, (0, 0, 255), -1)

                        # Update points for next frame
                        self.prev_pts = good_curr.reshape(-1, 1, 2)
                    else:
                        self.prev_pts = None

            elif self.method == "dense":
                # Method B: Dense Gunnar Farneback Optical Flow
                flow = cv2.calcOpticalFlowFarneback(
                    self.prev_gray, gray_smooth, None,
                    pyr_scale=0.5, levels=3, winsize=15, iterations=3, poly_n=5, poly_sigma=1.2, flags=0
                )

                # Compute motion magnitude and angle for HSV flow field
                mag, ang = cv2.cartToPolar(flow[..., 0], flow[..., 1])
                hsv = np.zeros((h, w, 3), dtype=np.uint8)
                hsv[..., 0] = ang * 180 / np.pi / 2 # Hue: Direction
                hsv[..., 1] = 255                   # Saturation: Full
                hsv[..., 2] = cv2.normalize(mag, None, 0, 255, cv2.NORM_MINMAX) # Value: Magnitude
                dense_flow_vis = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

                # Overlay grid motion vector arrows every 30 pixels
                step = 28
                y_coords, x_coords = np.mgrid[step//2:h:step, step//2:w:step].reshape(2, -1).astype(int)
                fx, fy = flow[y_coords, x_coords].T
                lines = np.vstack([x_coords, y_coords, x_coords + fx*2.5, y_coords + fy*2.5]).T.reshape(-1, 2, 2)
                lines = np.int32(lines)

                for (p1, p2) in lines:
                    length = np.hypot(p2[0] - p1[0], p2[1] - p1[1])
                    if length > 2:
                        cv2.arrowedLine(vis_frame, (p1[0], p1[1]), (p2[0], p2[1]), (0, 240, 255), 1, tipLength=0.3)

        # 3. Object Tracking, Speed Estimation & Tripwire Counting
        self._associate(detected_boxes, frame_bgr, dt, labels)

        # 4. Render Visual Overlays
        # Draw road calibration quad
        if self.mode == "traffic":
            cv2.polylines(vis_frame, [np.int32(self.road_quad)], isClosed=True, color=(255, 140, 0), thickness=2, lineType=cv2.LINE_AA)
            cv2.putText(vis_frame, "Road Homography Zone", (int(self.road_quad[0][0]), int(self.road_quad[0][1] - 8)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 140, 0), 1)

        # Draw virtual tripwire
        cv2.line(vis_frame, (0, self.tripwire_y), (w, self.tripwire_y), (0, 0, 255), 2, cv2.LINE_AA)
        cv2.putText(vis_frame, "Counting line" if dashboard else f"TRIPWIRE (COUNT: {self.vehicle_count})", (20, self.tripwire_y - 10),
                    cv2.FONT_HERSHEY_DUPLEX, 0.55, (0, 0, 255), 2)

        # Draw bounding boxes, IDs, trajectory trails, and speeds
        for obj_id, obj_info in self.active_objects.items():
            if obj_info["missed"]:
                continue
            cx, cy = obj_info["centroid"]
            sp = obj_info["speed"]
            speed_estimates.append(sp)

            # Draw trajectory history trail
            hist = obj_info["history"][-self.track_len:]
            for idx in range(1, len(hist)):
                cv2.line(vis_frame, hist[idx-1], hist[idx], (0, 255, 0), 2, cv2.LINE_AA)

            # Draw bounding box and speed tag
            unit = {"traffic": "km/h", "uncalibrated": "px/s"}.get(self.mode, "cm/s")
            locked = not dashboard and obj_id == self.locked_id
            color_box = (63, 201, 255) if locked else (176, 217, 185)
            x, y, bw, bh = obj_info["box"]
            cv2.rectangle(vis_frame, (x, y), (x+bw-1, y+bh-1), color_box, 3 if locked else 1)
            label = f"LOCK #{obj_id}  {sp:.1f} {unit}" if locked else f"#{obj_id}"
            if obj_info.get("label"):
                label = f"{obj_info['label']} {label}"
            origin = (max(2, min(x, w - 150 if locked else w - 34)), max(16, y - 5))
            cv2.putText(vis_frame, label, origin, cv2.FONT_HERSHEY_SIMPLEX, .48, (0, 0, 0), 3, cv2.LINE_AA)
            cv2.putText(vis_frame, label, origin, cv2.FONT_HERSHEY_SIMPLEX, .48, color_box, 1, cv2.LINE_AA)

        self.prev_gray = gray_smooth
        elapsed_ms = (time.perf_counter() - start_time) * 1000.0
        fps_instant = 1000.0 / elapsed_ms if elapsed_ms > 0 else 0.0

        # The dashboard displays telemetry outside the image.
        if not dashboard:
            cv2.putText(vis_frame, f"Algorithm: {self.method.upper()}", (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
            cv2.putText(vis_frame, f"FPS: {fps_instant:.1f} ({elapsed_ms:.1f} ms)", (20, 55), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 0), 2)

        return {
            "vis_frame": vis_frame,
            "dense_flow_vis": dense_flow_vis,
            "fg_clean": fg_clean,
            "vehicle_count": self.vehicle_count,
            "active_objects_count": len(speed_estimates),
            "speed_estimates": speed_estimates,
            "mean_speed": float(np.mean(speed_estimates)) if len(speed_estimates) > 0 else 0.0,
            "elapsed_ms": elapsed_ms,
            "fps": fps_instant
        }
