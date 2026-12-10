from datetime import datetime
import numpy as np

from app.camera import save_evidence_frame
from app.database import add_incident, init_db, upsert_camera
from app.voice_alert import speak_alert


def handle_litter_event(
    event: dict,
    frame,
    camera_id: str = "CAM-01",
    location: str = "Public Road Zone",
    lang: str = "en",
    play_audio: bool = True,
) -> dict:
    init_db()
    upsert_camera(camera_id=camera_id, camera_name=f"Camera {camera_id}", location=location)

    evidence_path = save_evidence_frame(frame, folder="evidence", prefix="litter_incident")

    if play_audio:
        speak_alert(lang=lang, block=False)

    now = datetime.now()
    date_str = now.strftime("%Y-%m-%d")
    time_str = now.strftime("%H:%M:%S")

    incident_id = add_incident(
        incident_type=event["incident_type"],
        date=date_str,
        time=time_str,
        camera_id=camera_id,
        location=location,
        confidence=round(float(event["confidence"]), 4),
        evidence_path=str(evidence_path),
        status="Pending",
        admin_remarks=f"People: {event.get('people_count', 0)}, Litter items: {event.get('litter_count', 1)}",
    )

    return {
        "incident_id": incident_id,
        "evidence_path": str(evidence_path),
        "date": date_str,
        "time": time_str,
    }


if __name__ == "__main__":
    dummy_frame = np.zeros((480, 640, 3), dtype=np.uint8)
    sample_event = {
        "incident_type": "Suspected Littering (bottle)",
        "label": "bottle",
        "confidence": 0.84,
        "people_count": 1,
        "litter_count": 1,
    }

    result = handle_litter_event(
        event=sample_event,
        frame=dummy_frame,
        camera_id="CAM-01",
        location="Public Road Zone",
        lang="en",
        play_audio=True,
    )
    print("Logged automated incident:", result)