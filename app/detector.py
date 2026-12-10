from pathlib import Path
from ultralytics import YOLO

MODEL_PATH = Path("models/yolov8n.pt")


def load_model(model_path: Path = MODEL_PATH) -> YOLO:
    model_path.parent.mkdir(parents=True, exist_ok=True)
    return YOLO(str(model_path))
import cv2

LITTER_CANDIDATE_LABELS = {
    "bottle",
    "cup",
    "wine glass",
    "bowl",
    "banana",
    "apple",
    "sandwich",
    "orange",
    "pizza",
    "donut",
    "cake",
}


def detect_frame(model: YOLO, frame, conf_threshold: float = 0.35) -> dict:
    results = model(frame, conf=conf_threshold, verbose=False)
    people = []
    litter_items = []
    other_items = []

    for result in results:
        if result.boxes is None:
            continue
        for box in result.boxes:
            cls_id = int(box.cls[0])
            label = model.names[cls_id]
            conf = float(box.conf[0])
            x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
            item = {
                "label": label,
                "confidence": conf,
                "bbox": (x1, y1, x2, y2),
            }

            if label == "person":
                people.append(item)
            elif label in LITTER_CANDIDATE_LABELS:
                litter_items.append(item)
            else:
                other_items.append(item)

    return {
        "people": people,
        "litter_items": litter_items,
        "other_items": other_items,
    }


def draw_detections(frame, detections: dict):
    annotated = frame.copy()

    for person in detections["people"]:
        x1, y1, x2, y2 = person["bbox"]
        cv2.rectangle(annotated, (x1, y1), (x2, y2), (255, 180, 0), 2)
        cv2.putText(
            annotated,
            f"person {person['confidence']:.2f}",
            (x1, max(20, y1 - 8)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 180, 0),
            2,
        )

    for item in detections["litter_items"]:
        x1, y1, x2, y2 = item["bbox"]
        cv2.rectangle(annotated, (x1, y1), (x2, y2), (0, 0, 255), 2)
        cv2.putText(
            annotated,
            f"{item['label']} {item['confidence']:.2f}",
            (x1, max(20, y1 - 8)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 0, 255),
            2,
        )

    return annotated

def test_detector_on_image(image_path: str) -> None:
    model = load_model()
    results = model(image_path, conf=0.35, verbose=False)

    for result in results:
        boxes = result.boxes
        if boxes is None or len(boxes) == 0:
            print("No objects detected in this frame.")
            return

        print(f"Detected {len(boxes)} object(s):")
        for box in boxes:
            cls_id = int(box.cls[0])
            label = model.names[cls_id]
            conf = float(box.conf[0])
            print(f"  - {label}: {conf:.2f}")


if __name__ == "__main__":
    sample_images = sorted(
        p for p in Path("evidence").glob("*.jpg") if not p.stem.startswith("annotated_")
    )
    if not sample_images:
        raise FileNotFoundError("No .jpg image found in evidence/ to test on.")

    latest_image = sample_images[-1]
    frame = cv2.imread(str(latest_image))
    if frame is None:
        raise RuntimeError(f"Could not read image: {latest_image}")

    model = load_model()
    detections = detect_frame(model, frame, conf_threshold=0.35)
    print(
        f"Image: {latest_image.name} | People: {len(detections['people'])} | "
        f"Litter candidates: {len(detections['litter_items'])}"
    )
    for item in detections["litter_items"]:
        print(f"  - Candidate: {item['label']} ({item['confidence']:.2f})")

    annotated = draw_detections(frame, detections)
    out_path = latest_image.parent / f"annotated_{latest_image.name}"
    cv2.imwrite(str(out_path), annotated)
    print(f"Saved annotated preview to: {out_path}")