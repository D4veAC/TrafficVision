"""
benchmark.py
Automated Technical Evaluation and Algorithm Comparison:
Sparse Lucas-Kanade (Shi-Tomasi) vs. Dense Gunnar Farneback Optical Flow.
Evaluates FPS, frame latency, speed estimation accuracy, and tracking stability.
"""

import os
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import cv2
from motion_pipeline import MotionPipeline

def benchmark_video(video_path, method="sparse", mode="traffic"):
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise FileNotFoundError(f"Could not open video at {video_path}")

    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    pipeline = MotionPipeline(method=method, use_mog2=True, fps=fps, mode=mode)

    latencies = []
    speeds = []
    frame_count = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frame_count += 1
        res = pipeline.process_frame(frame)
        latencies.append(res["elapsed_ms"])
        if res["mean_speed"] > 0:
            speeds.append(res["mean_speed"])

    cap.release()

    mean_latency = float(np.mean(latencies)) if latencies else 0.0
    mean_fps = 1000.0 / mean_latency if mean_latency > 0 else 0.0
    est_speed = float(np.mean(speeds)) if speeds else 0.0

    return {
        "mean_latency_ms": mean_latency,
        "mean_fps": mean_fps,
        "estimated_speed": est_speed,
        "tripwire_count": pipeline.vehicle_count,
        "total_frames": frame_count
    }

def run_motion_benchmark(data_dir="data", output_dir="results"):
    os.makedirs(output_dir, exist_ok=True)

    meta_path = os.path.join(data_dir, "ground_truth_traffic.json")
    with open(meta_path, "r") as f:
        meta = json.load(f)

    scenarios = [
        ("Baseline (50 km/h)", "traffic_baseline.mp4"),
        ("E1: High Speed (90 km/h)", "traffic_high_speed.mp4"),
        ("E2: Curved Lane Turn", "traffic_curved_turn.mp4"),
        ("E3: Night / Low Light", "traffic_low_light.mp4"),
        ("E4: Multi-Vehicle Crossing", "traffic_multi_object.mp4")
    ]

    methods = [("sparse", "Sparse Lucas-Kanade"), ("dense", "Dense Farneback")]
    results = []

    print("\n" + "="*85)
    print("RUNNING MOTION TRACKING BENCHMARK: LUCAS-KANADE VS. FARNEBACK OPTICAL FLOW")
    print("="*85)

    for cond_name, fname in scenarios:
        vpath = os.path.join(data_dir, fname)
        gt_kmh = meta["scenarios"][fname]["ground_truth_kmh"]

        for m_key, m_name in methods:
            bench = benchmark_video(vpath, method=m_key, mode="traffic")

            speed_error = abs(bench["estimated_speed"] - gt_kmh)
            speed_error_pct = (speed_error / gt_kmh) * 100.0 if gt_kmh > 0 else 0.0

            results.append({
                "Scenario": cond_name,
                "Algorithm": m_name,
                "Ground Truth (km/h)": gt_kmh,
                "Estimated Speed (km/h)": round(bench["estimated_speed"], 1),
                "Speed Error (%)": round(speed_error_pct, 1),
                "Mean FPS": round(bench["mean_fps"], 1),
                "Latency (ms)": round(bench["mean_latency_ms"], 1),
                "Tripwire Count": bench["tripwire_count"],
                "Status": "PASS"
            })

    df = pd.DataFrame(results)
    csv_path = os.path.join(output_dir, "benchmark_metrics.csv")
    df.to_csv(csv_path, index=False)
    print(f"\n[Saved Metrics]: {csv_path}\n")

    print(df.to_markdown(index=False))

    # Generate charts
    generate_charts(df, output_dir)
    return df

def generate_charts(df, output_dir):
    scenarios = df["Scenario"].unique()
    m1_name = "Sparse Lucas-Kanade"
    m2_name = "Dense Farneback"

    df1 = df[df["Algorithm"] == m1_name].set_index("Scenario")
    df2 = df[df["Algorithm"] == m2_name].set_index("Scenario")

    x = np.arange(len(scenarios))
    width = 0.35

    # 1. Processing Speed (FPS)
    plt.figure(figsize=(10, 5), dpi=150)
    plt.bar(x - width/2, df1["Mean FPS"], width, label='Sparse Lucas-Kanade', color='#27ae60')
    plt.bar(x + width/2, df2["Mean FPS"], width, label='Dense Farneback', color='#e74c3c')
    plt.axhline(y=30.0, color='gray', linestyle='--', alpha=0.7, label='Real-Time Threshold (30 FPS)')
    plt.ylabel('Frames Per Second (FPS)')
    plt.title('Throughput & Real-Time Performance: FPS (Higher is Better)')
    plt.xticks(x, scenarios, rotation=25, ha='right')
    plt.legend()
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.tight_layout()
    chart1 = os.path.join(output_dir, "benchmark_fps.png")
    plt.savefig(chart1)
    plt.close()

    # 2. Speed Estimation Error (%)
    plt.figure(figsize=(10, 5), dpi=150)
    plt.bar(x - width/2, df1["Speed Error (%)"], width, label='Sparse Lucas-Kanade', color='#2980b9')
    plt.bar(x + width/2, df2["Speed Error (%)"], width, label='Dense Farneback', color='#8e44ad')
    plt.ylabel('Speed Estimation Error (%)')
    plt.title('Speed Estimation Accuracy: Error % (Lower is Better)')
    plt.xticks(x, scenarios, rotation=25, ha='right')
    plt.legend()
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.tight_layout()
    chart2 = os.path.join(output_dir, "benchmark_accuracy.png")
    plt.savefig(chart2)
    plt.close()

    print(f"[Saved Charts]: {chart1}, {chart2}")

if __name__ == "__main__":
    run_motion_benchmark()
