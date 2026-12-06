# AI-Powered Autonomous Warehouse Robot (Cyberwave Physical AI)

An interactive 3D warehouse simulation and autonomous navigation project built on the **Cyberwave Physical AI Platform**.

## Live Working Project Link

* **Cyberwave Environment:** https://cyberwave.com/environment-viewer?uuid=91346d86-c0b5-4500-8377-4abf7d1c96d0&public_key=fL5eux9e0kn3KVwLcZLY5TV7mffgef5o2Aay-YLLMZE
* **Environment Slug:** `vikrant-sushilkumar-gawais-workspace/envs/realistic-indoor-warehouse-robotics-environment`
* **Primary Robot Twin:** `Warehouse AMR Go2` (`unitree/go2`, UUID `91903c29-a119-40b4-bd49-424e4c9173f0`)
* **Workflow:** `Warehouse AMR Demonstration` (`a6b9b95c-3579-4a91-b655-6001e22d53f2`, `execution_target: simulation`)

---

## Project Objective

Build an intelligent autonomous mobile robot (AMR) inside a realistic 3D indoor warehouse that can:
1. Observe its surroundings via a front-facing RGB camera (`front_camera`) and 4D LiDAR (`lidar_4d`).
2. Detect objects and obstacles (boxes, cartons, pallets, shelves, racks, and other robots) using AI computer vision (**Gemini Robotics ER 2 Preview** in Cyberwave Cloud Workflows, and **YOLO-World / YOLOv8** in Python 3.10).
3. Decide whether the forward navigation lane is clear or blocked (`Center Path Zone Filter` + decision gates).
4. Stop/alert on obstacle detection, steer around obstacles via safe bypass lanes (`navigation-avoid-south` / `navigation-avoid-north`), and continue to the target destination (`navigation-destination`, `navigation-destination-b`).

---

## Repository Structure

```text
cyberwave-warehouse-amr/
├── README.md
├── requirements.txt
├── .env.example
├── .gitignore
├── cyberwave_export/
│   ├── environment.json       # Exported 3D warehouse layout, racks, obstacles & waypoints
│   └── workflow.json          # Exported Cyberwave Workflow node graph & connections
└── src/
    ├── perception.py          # Python 3.10 YOLO-World / OpenCV obstacle detection & ROI check
    └── navigate.py            # Cyberwave Python SDK autonomous navigation & avoidance loop
```

---

## Warehouse Layout & Waypoints

* **Floor:** 24m × 18m concrete warehouse floor (`warehouse-floor`) with perimeter walls (`warehouse-shell`) and marked yellow navigation lanes.
* **Storage & Obstacles:** 4 multi-tier storage racks (`rack-a`..`rack-d`), shelving (`parts-shelves`), palletized loads, and aisle obstacles (`obstacle-carton-large`, `obstacle-carton-medium`, `obstacle-pallet`, `obstacle-small-a`, `obstacle-small-b`, and `Second AMR - Crossing obstacle test`).
* **Waypoints:**
  * `navigation-start`: `(-10.0, 0.0, 0.12)` — START staging pad
  * `navigation-avoid-south`: `(-3.0, -1.25, 0.12)` — South bypass lane
  * `navigation-avoid-north`: `(3.0, 1.15, 0.12)` — North bypass lane
  * `navigation-destination`: `(10.0, 0.0, 0.12)` — Dispatch arrival pad
  * `navigation-destination-b`: `(10.0, -6.0, 0.12)` — South receiving pad

---

## Running on the Cyberwave Web Platform

1. Open [the Cyberwave Environment](https://app.cyberwave.com/environments/91346d86-c0b5-4500-8377-4abf7d1c96d0).
2. Switch the top-left viewport mode to **Simulate** (Flask icon) and ensure **MuJoCo** simulation is running.
3. Open the **Workflows** tab → **`Warehouse AMR Demonstration`** → click **`▶ Run`**.
4. Inspect **`Executions`** and **`Alerts`** to view the captured camera frame, AI detections, annotated frame, and navigation progress.

---

## Running Locally with Python 3.10 + YOLO

1. Create and activate a Python 3.10 virtual environment:
   ```powershell
   py -3.10 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
2. Copy `.env.example` to `.env` and set your `CYBERWAVE_API_KEY`:
   ```powershell
   $env:CYBERWAVE_API_KEY="your_api_key_here"
   ```
3. Run the autonomous navigation script:
   ```powershell
   python src/navigate.py
   ```
