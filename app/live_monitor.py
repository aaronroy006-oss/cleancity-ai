import cv2

from app.camera import open_video_source, save_evidence_frame
from app.detector import detect_frame, draw_detections, load_model
from app.litter_logic import LitterAlertTracker
from app.pipeline import handle_litter_event


def run_live_monitor(
    source: int | str = 0,
    conf_threshold: float = 0.50,
    cooldown_seconds: float = 10.0,
    camera_id: str = "CAM-01",
    location: str = "Public Road Zone",
    lang: str = "en",
) -> None:
    model = load_model()
    cap = open_video_source(source)
    tracker = LitterAlertTracker(cooldown_seconds=cooldown_seconds)
    window_name = "CleanCity AI - Automated Monitor"
    print("Automated monitor started. Press 's' for manual snapshot, or 'q' to quit.")

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("End of stream or unable to read frame.")
                break

            detections = detect_frame(model, frame, conf_threshold=conf_threshold)
            annotated = draw_detections(frame, detections)

            event = tracker.evaluate(detections)
            if event is not None:
                logged = handle_litter_event(
                    event=event,
                    frame=annotated,
                    camera_id=camera_id,
                    location=location,
                    lang=lang,
                    play_audio=True,
                )
                print(
                    f"[ALERT] Incident #{logged['incident_id']} logged at {logged['time']} "
                    f"({event['incident_type']}, conf={event['confidence']:.2f})"
                )

            status_text = (
                f"People: {len(detections['people'])} | "
                f"Litter items: {len(detections['litter_items'])}"
            )
            cv2.putText(
                annotated,
                status_text,
                (15, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.75,
                (0, 255, 0),
                2,
            )

            cv2.imshow(window_name, annotated)
            key = cv2.waitKey(1) & 0xFF
            if key == ord("s"):
                saved_path = save_evidence_frame(annotated, prefix="live_det")
                print(f"Saved manual snapshot: {saved_path}")
            elif key == ord("q"):
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    run_live_monitor(source=0, lang="en")