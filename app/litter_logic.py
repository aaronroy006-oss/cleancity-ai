import time
from dataclasses import dataclass, field


@dataclass
class LitterAlertTracker:
    cooldown_seconds: float = 10.0
    last_trigger_time: float = field(default=0.0, init=False)

    def evaluate(self, detections: dict, now: float | None = None) -> dict | None:
        current_time = time.monotonic() if now is None else now
        people = detections.get("people", [])
        litter_items = detections.get("litter_items", [])

        if not people or not litter_items:
            return None

        if current_time - self.last_trigger_time < self.cooldown_seconds:
            return None

        self.last_trigger_time = current_time
        top_item = max(litter_items, key=lambda x: x["confidence"])
        return {
            "incident_type": f"Suspected Littering ({top_item['label']})",
            "label": top_item["label"],
            "confidence": float(top_item["confidence"]),
            "people_count": len(people),
            "litter_count": len(litter_items),
        }


if __name__ == "__main__":
    tracker = LitterAlertTracker(cooldown_seconds=5.0)
    sample_detections = {
        "people": [{"label": "person", "confidence": 0.92, "bbox": (10, 10, 100, 200)}],
        "litter_items": [{"label": "bottle", "confidence": 0.78, "bbox": (120, 140, 150, 190)}],
    }

    first = tracker.evaluate(sample_detections, now=100.0)
    second_too_soon = tracker.evaluate(sample_detections, now=102.0)
    third_after_cooldown = tracker.evaluate(sample_detections, now=106.0)

    print("First trigger:", first)
    print("Within cooldown (should be None):", second_too_soon)
    print("After cooldown:", third_after_cooldown)