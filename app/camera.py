import cv2


def open_video_source(source: int | str = 0) -> cv2.VideoCapture:
    cap = cv2.VideoCapture(source)
    if not cap.isOpened():
        raise RuntimeError(f"Could not open video source: {source}")
    return cap


def preview_camera(source: int | str = 0, window_name: str = "CleanCity AI - Camera Test") -> None:
    cap = open_video_source(source)
    print("Camera started. Press 'q' inside the video window to quit.")

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("End of stream or unable to read frame.")
                break

            cv2.imshow(window_name, frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()
from datetime import datetime
from pathlib import Path


def save_evidence_frame(frame, folder: str = "evidence", prefix: str = "incident") -> Path:
    evidence_dir = Path(folder)
    evidence_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    file_path = evidence_dir / f"{prefix}_{timestamp}.jpg"
    success = cv2.imwrite(str(file_path), frame)
    if not success:
        raise RuntimeError(f"Failed to save evidence frame to: {file_path}")
    return file_path

if __name__ == "__main__":
    cap = open_video_source(0)
    window_name = "CleanCity AI - Camera Test"
    print("Camera started. Press 's' to save a test frame, or 'q' to quit.")

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("End of stream or unable to read frame.")
                break

            cv2.imshow(window_name, frame)
            key = cv2.waitKey(1) & 0xFF
            if key == ord("s"):
                saved_path = save_evidence_frame(frame, prefix="test_snap")
                print(f"Saved test frame to: {saved_path}")
            elif key == ord("q"):
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()