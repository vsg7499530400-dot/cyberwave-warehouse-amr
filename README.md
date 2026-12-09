<div align="center">

<img src="./assets/header.svg" alt="Cyberwave Warehouse AMR Header" width="100%" />

<br/><br/>

<a href="https://app.cyberwave.com/environments/91346d86-c0b5-4500-8377-4abf7d1c96d0">
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=19&duration=3200&pause=1000&color=38BDF8&center=true&vCenter=true&width=720&lines=AI-Powered+Autonomous+Warehouse+Robot+(Cyberwave+Physical+AI);Unitree+Go2+Twin+%7C+MuJoCo+3D+Simulation+%7C+RGB+%2B+4D+LiDAR;YOLOv8-World+%2B+OpenCV+%2B+Gemini+Robotics+ER+2+Perception;Center+Corridor+ROI+Filtering+%26+Autonomous+Bypass+Navigation" alt="Typing Animation" />
</a>

<br/>

<p>
  <img src="https://img.shields.io/badge/Python-3.10-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10" />
  <img src="https://img.shields.io/badge/YOLO--World-Ultralytics-00FFFF?style=for-the-badge&logo=yolo&logoColor=black" alt="YOLO-World" />
  <img src="https://img.shields.io/badge/OpenCV-4.9%2B-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white" alt="OpenCV" />
  <img src="https://img.shields.io/badge/NumPy-1.26%2B-013243?style=for-the-badge&logo=numpy&logoColor=white" alt="NumPy" />
  <img src="https://img.shields.io/badge/Cyberwave-Physical%20AI-818CF8?style=for-the-badge&logo=probot&logoColor=white" alt="Cyberwave Physical AI" />
  <img src="https://img.shields.io/badge/License-MIT-10B981?style=for-the-badge" alt="MIT License" />
</p>

<p>
  <a href="https://app.cyberwave.com/environments/91346d86-c0b5-4500-8377-4abf7d1c96d0">
    <img src="https://img.shields.io/badge/Launch%20Live%20Simulation-Cyberwave%20App-38BDF8?style=for-the-badge&logo=googlechrome&logoColor=black" alt="Launch Live Simulation" />
  </a>
  <a href="https://cyberwave.com/vikrant-sushilkumar-gawais-workspace/envs/realistic-indoor-warehouse-robotics-environment">
    <img src="https://img.shields.io/badge/Workspace-Realistic%20Warehouse%20Env-6366F1?style=for-the-badge" alt="Cyberwave Workspace" />
  </a>
</p>

<img src="https://skillicons.dev/icons?i=python,opencv,vscode,git,github" alt="Technology Stack Icons" />

</div>

---

## Project Overview

**Cyberwave Warehouse AMR** is an interactive 3D warehouse simulation and autonomous mobile robot (AMR) navigation project built on the **Cyberwave Physical AI Platform**. It combines a **Unitree Go2 (`unitree/go2`)** digital twin running in **MuJoCo** with real-time **AI computer vision** (both **Gemini Robotics ER 2 Preview** inside Cyberwave Cloud Workflows and **YOLO-World + OpenCV** in Python 3.10) to detect obstacles and execute safe bypass lane maneuvers.

### Live Simulation & Twin Metadata

| Resource | Details |
| :--- | :--- |
| **Live Cyberwave App** | [Open Warehouse Environment](https://app.cyberwave.com/environments/91346d86-c0b5-4500-8377-4abf7d1c96d0) |
| **Workspace URL** | [Realistic Indoor Warehouse Robotics Environment](https://cyberwave.com/vikrant-sushilkumar-gawais-workspace/envs/realistic-indoor-warehouse-robotics-environment) |
| **Primary Robot Twin** | `Warehouse AMR Go2` (`unitree/go2`, UUID `91903c29-a119-40b4-bd49-424e4c9173f0`) |
| **Workflow Target** | `Warehouse AMR Demonstration` (`a6b9b95c-3579-4a91-b655-6001e22d53f2`, `simulation`) |

---

## System & Perception Architecture

<div align="center">
  <img src="./assets/architecture.svg" alt="Cyberwave AMR Perception and Navigation Architecture" width="100%" />
</div>

### Control Loop Sequence Diagram

```mermaid
sequenceDiagram
    participant Sim as Cyberwave MuJoCo Twin (unitree/go2)
    participant Nav as src/navigate.py
    participant Det as src/perception.py (YOLOWorld)
    Sim->>Nav: Stream front_camera JPEG bytes
    Nav->>Det: cv2.imdecode -> analyze(frame)
    Det->>Det: Detect 7 warehouse classes (conf=0.30)
    Det->>Det: Filter near-field ROI (y2>=0.35h, h>=0.12h)
    Det-->>Nav: PerceptionResult(path_clear, left_clear, right_clear)
    alt path_clear == True
        Nav->>Sim: move_forward(0.4)
    else left_clear == True
        Nav->>Sim: stop() -> turn_left(0.4) -> move_forward(0.4)
    else right_clear == True
        Nav->>Sim: stop() -> turn_right(0.4) -> move_forward(0.4)
    else All Lanes Blocked
        Nav->>Sim: stop() + [ALERT] Log
    end
```

### Obstacle Avoidance Decision Flow

```mermaid
flowchart TD
    Frame["Capture front_camera Frame"] --> YOLO["YOLOWorld (yolov8s-worldv2.pt)\nClasses: box, carton, pallet, shelf, rack, robot, obstacle"]
    YOLO --> Near{"Near-Field Check\ny2 >= 35% H and box_h >= 12% H?"}
    Near -- No --> Clear["Ignore Distant / Noise Detections"]
    Near -- Yes --> Zone{"Corridor X-Axis Check\nLeft (<32%) · Center (32-68%) · Right (>68%)"}
    Zone --> C1{"Center Clear?"}
    C1 -- Yes --> Fwd["PATH CLEAR -> move_forward(0.4)"]
    C1 -- No --> C2{"Left Clear?"}
    C2 -- Yes --> Left["AVOID LEFT -> stop, turn_left(0.4), move_forward(0.4)"]
    C2 -- No --> C3{"Right Clear?"}
    C3 -- Yes --> Right["AVOID RIGHT -> stop, turn_right(0.4), move_forward(0.4)"]
    C3 -- No --> Stop["BLOCKED -> stop() & Alert"]
```

---

## Core Modules & Capabilities

| File / Folder | Responsibility |
| :--- | :--- |
| [`src/perception.py`](src/perception.py) | `WarehouseObstacleDetector` running `YOLOWorld("yolov8s-worldv2.pt")` over 7 open-vocabulary warehouse classes, filtering distant/small objects, and returning `PerceptionResult` lane flags + annotated OpenCV frames. |
| [`src/navigate.py`](src/navigate.py) | Connects to `Cyberwave().affect("simulation")`, streams `front_camera` frames from `unitree/go2`, executes forward/left/right/stop motion primitives, and renders a live OpenCV HUD (`q` to quit). |
| [`cyberwave_export/environment.json`](cyberwave_export/environment.json) | Exported 3D warehouse scene layout, storage racks, obstacles, and navigation waypoints. |
| [`cyberwave_export/workflow.json`](cyberwave_export/workflow.json) | Exported Cyberwave Cloud Workflow graph connecting Gemini Robotics ER 2 Preview and `Center Path Zone Filter` gates. |

---

## Warehouse Layout & Waypoints

- **Floor & Arena:** `24m × 18m` concrete warehouse floor (`warehouse-floor`) with perimeter walls (`warehouse-shell`) and marked yellow navigation lanes.
- **Storage & Obstacles:** 4 multi-tier storage racks (`rack-a`..`rack-d`), shelving (`parts-shelves`), palletized loads, and aisle obstacles (`obstacle-carton-large`, `obstacle-carton-medium`, `obstacle-pallet`, `obstacle-small-a`, `obstacle-small-b`, and `Second AMR - Crossing obstacle test`).

| Waypoint ID | Coordinates `(X, Y, Z)` | Role |
| :--- | :--- | :--- |
| `navigation-start` | `(-10.0, 0.0, 0.12)` | START staging pad |
| `navigation-avoid-south` | `(-3.0, -1.25, 0.12)` | South bypass lane |
| `navigation-avoid-north` | `(3.0, 1.15, 0.12)` | North bypass lane |
| `navigation-destination` | `(10.0, 0.0, 0.12)` | Dispatch arrival pad |
| `navigation-destination-b` | `(10.0, -6.0, 0.12)` | South receiving pad |

---

## Quick Start

### Option A: Run in Cyberwave Web Simulation
1. Open [the Cyberwave Environment](https://app.cyberwave.com/environments/91346d86-c0b5-4500-8377-4abf7d1c96d0).
2. Switch the top-left viewport mode to **Simulate** (Flask icon) and ensure **MuJoCo** simulation is active.
3. Open **Workflows** → **`Warehouse AMR Demonstration`** → click **`Run`**.
4. Inspect **Executions** and **Alerts** for captured camera frames, detections, and navigation state.

### Option B: Run Locally with Python 3.10 + YOLO-World
```powershell
# 1. Clone the repository
git clone https://github.com/vsg7499530400-dot/cyberwave-warehouse-amr.git
cd cyberwave-warehouse-amr

# 2. Create and activate a Python 3.10 virtual environment
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 3. Configure environment variables (copy .env.example to .env)
$env:CYBERWAVE_API_KEY="your_api_key_here"

# 4. Start the autonomous navigation loop (press 'q' to stop)
python src/navigate.py
```

---

## Reference Links

- [Cyberwave Physical AI Platform](https://cyberwave.com/)
- [Live Warehouse Simulation Environment](https://app.cyberwave.com/environments/91346d86-c0b5-4500-8377-4abf7d1c96d0)
- [Ultralytics YOLO-World Documentation](https://docs.ultralytics.com/models/yolo-world/)
- [OpenCV Python Documentation](https://docs.opencv.org/)
- [MuJoCo Physics Engine](https://mujoco.org/)

---

<div align="center">
  <img src="./assets/footer.svg" alt="Cyberwave Warehouse AMR Footer" width="100%" />
</div>
