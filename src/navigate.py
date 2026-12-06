"""Autonomous warehouse navigation loop using Cyberwave SDK + YOLO-World perception."""

import os
import time
import cv2
import numpy as np
from cyberwave import Cyberwave

from perception import WarehouseObstacleDetector


ENV_ID = os.getenv(
    "CYBERWAVE_ENVIRONMENT_ID", "91346d86-c0b5-4500-8377-4abf7d1c96d0"
)
TWIN_ID = os.getenv("CYBERWAVE_TWIN_ID", "91903c29-a119-40b4-bd49-424e4c9173f0")


def main() -> None:
    """Run perception-guided navigation in Cyberwave simulation mode."""
    if not os.getenv("CYBERWAVE_API_KEY"):
        raise RuntimeError("Set CYBERWAVE_API_KEY in your environment before running.")

    cw = Cyberwave()
    cw.affect("simulation")

    amr = cw.twin(
        "unitree/go2",
        twin_id=TWIN_ID,
        environment_id=ENV_ID,
    )
    detector = WarehouseObstacleDetector()

    print("Connected to Cyberwave AMR:", TWIN_ID)
    print("Press 'q' in the preview window to stop.")

    try:
        while True:
            raw_bytes = amr.get_frame(sensor_id="front_camera")
            arr = np.frombuffer(raw_bytes, dtype=np.uint8)
            frame = cv2.imdecode(arr, cv2.IMREAD_COLOR)
            if frame is None:
                time.sleep(0.2)
                continue

            res = detector.analyze(frame)

            if res.path_clear:
                state = "PATH CLEAR -> MOVING FORWARD"
                amr.move_forward(0.4)
            elif res.left_clear:
                state = "OBSTACLE AHEAD -> AVOIDING LEFT"
                amr.stop()
                amr.turn_left(0.4)
                amr.move_forward(0.4)
            elif res.right_clear:
                state = "OBSTACLE AHEAD -> AVOIDING RIGHT"
                amr.stop()
                amr.turn_right(0.4)
                amr.move_forward(0.4)
            else:
                state = "BLOCKED -> STOPPED & REPORTING"
                amr.stop()
                print("[ALERT] No safe path available; remaining stopped.")

            cv2.putText(
                res.annotated_frame,
                state,
                (16, 32),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0) if res.path_clear else (0, 165, 255),
                2,
            )
            cv2.imshow("Cyberwave AMR Front Camera (YOLO-World)", res.annotated_frame)
            if cv2.waitKey(100) & 0xFF == ord("q"):
                break
    finally:
        amr.stop()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
