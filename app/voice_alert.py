import hashlib
from pathlib import Path
from gtts import gTTS
from playsound3 import playsound

ALERTS_DIR = Path("alerts")

ALERT_MESSAGES = {
    "en": "Please do not litter in public areas. Use the nearest waste bin.",
    "hi": "कृपया सार्वजनिक स्थानों पर कचरा न फैलाएं। पास के कूड़ेदान का उपयोग करें।",
    "ml": "പൊതുസ്ഥലങ്ങളിൽ മാലിന്യം വലിച്ചെറിയരുത്. അടുത്തുള്ള ബിൻ ഉപയോഗിക്കുക.",
}


def get_alert_audio_path(text: str, lang: str = "en") -> Path:
    ALERTS_DIR.mkdir(parents=True, exist_ok=True)
    digest = hashlib.md5(f"{lang}:{text}".encode("utf-8")).hexdigest()[:12]
    return ALERTS_DIR / f"alert_{lang}_{digest}.mp3"


def speak_alert(lang: str = "en", custom_text: str | None = None, block: bool = False) -> Path:
    lang_code = lang if lang in ALERT_MESSAGES else "en"
    message = custom_text if custom_text else ALERT_MESSAGES[lang_code]
    audio_path = get_alert_audio_path(message, lang_code)

    if not audio_path.exists():
        tts = gTTS(text=message, lang=lang_code)
        tts.save(str(audio_path))

    playsound(str(audio_path), block=block)
    return audio_path


if __name__ == "__main__":
    for code in ("en", "ml", "hi"):
        print(f"Testing {code} voice alert...")
        saved_mp3 = speak_alert(lang=code, block=True)
        print(f"  Cached at: {saved_mp3}")