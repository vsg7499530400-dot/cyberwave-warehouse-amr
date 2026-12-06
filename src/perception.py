"""YOLO-World perception module for warehouse obstacle detection and lane clearance."""

from dataclasses import dataclass
from typing import List, Tuple
import numpy as np
from ultralytics import YOLOWorld


WAREHOUSE_CLASSES = ["box", "carton", "pallet", "shelf", "rack", "robot", "obstacle"]


@dataclass
class PerceptionResult:
    """Structured perception output for a single camera frame."""

    path_clear: bool
    left_clear: bool
    right_clear: bool
    detections: List[Tuple[str, float, Tuple[int, int, int, int]]]
    annotated_frame: np.ndarray


class WarehouseObstacleDetector:
    """Open-vocabulary YOLO-World detector with forward-corridor clearance checks."""

    def __init__(self, model_name: str = "yolov8s-worldv2.pt", conf: float = 0.30):
        self.model = YOLOWorld(model_name)
        self.model.set_classes(WAREHOUSE_CLASSES)
        self.conf = conf

    def analyze(self, frame_bgr: np.ndarray) -> PerceptionResult:
        """Detect obstacles and determine whether center, left, and right lanes are clear."""
        h, w = frame_bgr.shape[:2]
        cx_min, cx_max = int(w * 0.32), int(w * 0.68)
        cy_min = int(h * 0.35)

        results = self.model.predict(frame_bgr, conf=self.conf, verbose=False)
        annotated = results[0].plot()

        detections: List[Tuple[str, float, Tuple[int, int, int, int]]] = []
        center_blocked = False
        left_blocked = False
        right_blocked = False

        for box in results[0].boxes:
            x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
            cls_name = results[0].names[int(box.cls[0])]
            score = float(box.conf[0])
            detections.append((cls_name, score, (x1, y1, x2, y2)))

            # Ignore distant objects high in the frame
            if y2 < cy_min:
                continue

            bx_center = (x1 + x2) // 2
            # Large enough to be a near-field obstacle (>12% of frame height)
            if (y2 - y1) < int(h * 0.12):
                continue

            if cx_min <= bx_center <= cx_max or (x1 < cx_max and x2 > cx_min):
                center_blocked = True
            if bx_center < cx_min:
                left_blocked = True
            if bx_center > cx_max:
                right_blocked = True

        return PerceptionResult(
            path_clear=not center_blocked,
            left_clear=not left_blocked,
            right_clear=not right_blocked,
            detections=detections,
            annotated_frame=annotated,
        )
