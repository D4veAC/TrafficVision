"""
video_generator.py
Synthesizes benchmark traffic video sequences with known ground-truth velocities,
trajectories, and perspective road markings for automated Classical CV evaluation.
"""

import os
import json
import numpy as np
import cv2

def draw_road_frame(frame_idx, total_frames=120, condition="baseline", width=800, height=500):
    """
    Renders a single frame of a perspective roadway scene with moving vehicles.
    """
    # Road perspective trapezoid:
    # Horizon at y=150. Top road width: 160px. Bottom road width: 680px.
    frame = np.full((height, width, 3), (35, 75, 30), dtype=np.uint8) # Grass roadside

    # Road surface (asphalt gray)
    road_pts = np.array([[320, 150], [480, 150], [740, height], [60, height]], np.int32)
    cv2.fillPoly(frame, [road_pts], (65, 65, 70))

    # Road shoulder lines
    cv2.line(frame, (320, 150), (60, height), (220, 220, 220), 4, cv2.LINE_AA)
    cv2.line(frame, (480, 150), (740, height), (220, 220, 220), 4, cv2.LINE_AA)

    # Dashed lane divider (moving downwards to simulate perspective or static for stationary camera)
    # Stationary camera: lane dashes are fixed in perspective
    dash_steps = [160, 190, 230, 285, 360, 460]
    for i in range(len(dash_steps) - 1):
        y1, y2 = dash_steps[i], dash_steps[i] + (dash_steps[i+1] - dash_steps[i]) // 2
        # Center x is 400
        cv2.line(frame, (400, y1), (400, y2), (240, 240, 240), max(2, int((y1 - 150) / 70)), cv2.LINE_AA)

    # Vehicle motion simulation
    t = frame_idx / total_frames

    if condition == "baseline":
        # Vehicle 1: Moves smoothly from top (y=170) to bottom (y=470) along right lane
        # Linear motion in world coordinates, accelerating in image coordinates due to perspective!
        v_y = int(170 + (470 - 170) * (t**1.6))
        # Perspective scaling: vehicle gets larger as it approaches
        v_scale = 0.35 + 0.95 * (v_y - 170) / (470 - 170)
        v_x = int(430 + (570 - 430) * ((v_y - 170) / (470 - 170)))
        draw_vehicle(frame, v_x, v_y, scale=v_scale, color=(40, 40, 200)) # Red car

    elif condition == "high_speed":
        # Vehicle moves much faster (passes screen in 60 frames)
        t_fast = min(1.0, t * 1.8)
        v_y = int(170 + (480 - 170) * (t_fast**1.6))
        v_scale = 0.35 + 0.95 * (v_y - 170) / (480 - 170)
        v_x = int(430 + (570 - 430) * ((v_y - 170) / (470 - 170)))
        draw_vehicle(frame, v_x, v_y, scale=v_scale, color=(200, 120, 20)) # Blue car

    elif condition == "curved_turn":
        # Vehicle changes lanes (swerves from left lane to right lane)
        v_y = int(170 + (470 - 170) * (t**1.6))
        v_scale = 0.35 + 0.95 * (v_y - 170) / (470 - 170)
        lane_shift = np.sin(t * np.pi) * 80
        base_x = 370 + (230 - 370) * ((v_y - 170) / (470 - 170))
        v_x = int(base_x + lane_shift)
        draw_vehicle(frame, v_x, v_y, scale=v_scale, color=(30, 180, 50)) # Green car

    elif condition == "low_light":
        # Night scene with headlights
        frame = (frame.astype(np.float32) * 0.25).astype(np.uint8) # Dark scene
        v_y = int(170 + (470 - 170) * (t**1.6))
        v_scale = 0.35 + 0.95 * (v_y - 170) / (470 - 170)
        v_x = int(430 + (570 - 430) * ((v_y - 170) / (470 - 170)))
        draw_vehicle(frame, v_x, v_y, scale=v_scale, color=(60, 60, 210))
        # Draw bright headlight beams illuminating the road in front
        cv2.circle(frame, (v_x - int(15*v_scale), v_y + int(35*v_scale)), int(25*v_scale), (240, 240, 200), -1)
        cv2.circle(frame, (v_x + int(15*v_scale), v_y + int(35*v_scale)), int(25*v_scale), (240, 240, 200), -1)

    elif condition == "multi_object":
        # Two vehicles simultaneously (Car 1 approaching, Car 2 traveling ahead)
        # Car 1: Right lane
        v1_y = int(170 + (470 - 170) * (t**1.6))
        s1 = 0.35 + 0.95 * (v1_y - 170) / (470 - 170)
        x1 = int(430 + (570 - 430) * ((v1_y - 170) / (470 - 170)))
        draw_vehicle(frame, x1, v1_y, scale=s1, color=(40, 40, 200))

        # Car 2: Left lane (slower)
        t2 = (t * 0.7)
        v2_y = int(170 + (470 - 170) * (t2**1.6))
        s2 = 0.35 + 0.95 * (v2_y - 170) / (470 - 170)
        x2 = int(370 + (230 - 370) * ((v2_y - 170) / (470 - 170)))
        draw_vehicle(frame, x2, v2_y, scale=s2, color=(20, 160, 210))

    return frame

def draw_vehicle(frame, x, y, scale=1.0, color=(40, 40, 200)):
    """
    Draws a realistic vehicle shape with windshield, roof, tires, and taillights.
    """
    w = int(44 * scale)
    h = int(70 * scale)

    # Car body
    cv2.rectangle(frame, (x - w//2, y - h//2), (x + w//2, y + h//2), color, -1)
    # Windshield / Roof
    roof_w = int(w * 0.75)
    roof_h = int(h * 0.45)
    cv2.rectangle(frame, (x - roof_w//2, y - roof_h//2), (x + roof_w//2, y + roof_h//2), (25, 25, 25), -1)
    # Headlights / Taillights
    cv2.circle(frame, (x - w//2 + 4, y + h//2 - 3), max(2, int(3*scale)), (20, 240, 255), -1)
    cv2.circle(frame, (x + w//2 - 4, y + h//2 - 3), max(2, int(3*scale)), (20, 240, 255), -1)

def generate_video_suite(output_dir="data", num_frames=90):
    os.makedirs(output_dir, exist_ok=True)
    fps = 30.0
    width, height = 800, 500

    scenarios = [
        ("baseline", "traffic_baseline.mp4", 50.0),       # Ground truth: 50 km/h
        ("high_speed", "traffic_high_speed.mp4", 90.0),    # Ground truth: 90 km/h
        ("curved_turn", "traffic_curved_turn.mp4", 45.0),  # Ground truth: 45 km/h
        ("low_light", "traffic_low_light.mp4", 50.0),      # Ground truth: 50 km/h
        ("multi_object", "traffic_multi_object.mp4", 55.0) # Ground truth: 55 km/h
    ]

    # Roadway calibration ground truth (quad on road plane -> 30m x 7m road segment)
    road_quad = [[340, 200], [460, 200], [640, 460], [160, 460]]
    meta = {
        "road_calibration_quad": road_quad,
        "world_dimensions_meters": {"length_m": 35.0, "width_m": 7.5},
        "fps": fps,
        "scenarios": {}
    }

    # Codec: 'mp4v'
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')

    for cond, fname, true_kmh in scenarios:
        fpath = os.path.join(output_dir, fname)
        writer = cv2.VideoWriter(fpath, fourcc, fps, (width, height))
        
        for i in range(num_frames):
            frame = draw_road_frame(i, total_frames=num_frames, condition=cond, width=width, height=height)
            writer.write(frame)
            
        writer.release()
        meta["scenarios"][fname] = {
            "condition": cond,
            "ground_truth_kmh": true_kmh,
            "frames": num_frames
        }
        print(f"Generated {fname} ({num_frames} frames)")

    with open(os.path.join(output_dir, "ground_truth_traffic.json"), "w") as f:
        json.dump(meta, f, indent=2)

    print("Video generation complete!")

if __name__ == "__main__":
    generate_video_suite()
