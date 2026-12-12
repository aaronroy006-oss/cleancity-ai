import os
import tempfile
import threading
import time
from pathlib import Path
from app.voice_config import load_voice_config

_last_alert_time = 0.0
_lock = threading.Lock()


def _speak_pyttsx3(text: str, lang: str) -> None:
    import pyttsx3

    engine = pyttsx3.init()
    for voice in engine.getProperty("voices"):
        lang_tag = "".join(str(v).lower() for v in getattr(voice, "languages", []))
        name = (getattr(voice, "name", "") or "").lower()
        if lang in lang_tag or (lang == "hi" and "hindi" in name) or (lang == "ml" and "malayalam" in name):
            engine.setProperty("voice", voice.id)
            break
    engine.say(text)
    engine.runAndWait()
    engine.stop()


def _speak_gtts(text: str, lang_code: str) -> None:
    from gtts import gTTS

    tmp_file = Path(tempfile.gettempdir()) / f"cleancity_alert_{lang_code}.mp3"
    tts = gTTS(text=text, lang=lang_code)
    tts.save(str(tmp_file))

    try:
        import pygame

        if not pygame.mixer.get_init():
            pygame.mixer.init()
        pygame.mixer.music.load(str(tmp_file))
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            time.sleep(0.1)
        pygame.mixer.music.unload()
    except Exception:
        os.startfile(str(tmp_file))


def trigger_litter_voice_alert(location: str = "monitored zone", incident_type: str = "Litter") -> None:
    global _last_alert_time
    cfg = load_voice_config()
    if not cfg.get("enabled", True):
        return

    now = time.monotonic()
    cooldown = float(cfg.get("cooldown_seconds", 15))
    with _lock:
        if now - _last_alert_time < cooldown:
            return
        _last_alert_time = now

    lang = cfg.get("language", "en")
    template = cfg["messages"].get(lang) or cfg["messages"]["en"]
    spoken_text = template.format(location=location, incident_type=incident_type)

    def _worker() -> None:
        try:
            if cfg.get("engine") == "pyttsx3":
                _speak_pyttsx3(spoken_text, lang)
            else:
                gtts_lang = cfg["gtts_lang_map"].get(lang, "en")
                _speak_gtts(spoken_text, gtts_lang)
        except Exception as exc:
            print(f"[Voice Alert Warning] {exc}")

    threading.Thread(target=_worker, daemon=True).start()