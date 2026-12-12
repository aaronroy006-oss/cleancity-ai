import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_PATH = BASE_DIR / "config" / "voice_alerts.json"

DEFAULT_VOICE_CONFIG = {
    "enabled": True,
    "language": "en",
    "engine": "gtts",
    "cooldown_seconds": 15,
    "messages": {
        "en": "Litter detected near {location}. Please dispose of waste in designated bins.",
        "hi": "{location} \u0915\u0947 \u092a\u093e\u0938 \u0915\u091a\u0930\u093e \u092a\u093e\u092f\u093e \u0917\u092f\u093e \u0939\u0948\u0964 \u0915\u0943\u092a\u092f\u093e \u0915\u091a\u0930\u093e \u0928\u093f\u0930\u094d\u0927\u093e\u0930\u093f\u0924 \u0915\u0942\u0921\u093c\u0947\u0926\u093e\u0928 \u092e\u0947\u0902 \u0939\u0940 \u0921\u093e\u0932\u0947\u0902\u0964",
        "ml": "{location} \u0d38\u0d2e\u0d40\u0d2a\u0d02 \u0d2e\u0d3e\u0d32\u0d3f\u0d28\u0d4d\u0d2f\u0d02 \u0d15\u0d23\u0d4d\u0d1f\u0d46\u0d24\u0d4d\u0d24\u0d3f. \u0d26\u0d2f\u0d35\u0d3e\u0d2f\u0d3f \u0d2e\u0d3e\u0d32\u0d3f\u0d28\u0d4d\u0d2f\u0d02 \u0d28\u0d3f\u0d36\u0d4d\u0d1a\u0d3f\u0d24 \u0d2c\u0d3f\u0d28\u0d4d\u0d28\u0d3f\u0d7d \u0d28\u0d3f\u0d15\u0d4d\u0d37\u0d47\u0d2a\u0d3f\u0d15\u0d4d\u0d15\u0d41\u0d15."
    },
    "gtts_lang_map": {
        "en": "en",
        "hi": "hi",
        "ml": "ml"
    }
}


def load_voice_config() -> dict:
    if not CONFIG_PATH.exists():
        CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
        CONFIG_PATH.write_text(
            json.dumps(DEFAULT_VOICE_CONFIG, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        return DEFAULT_VOICE_CONFIG.copy()

    data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    merged = DEFAULT_VOICE_CONFIG.copy()
    merged.update(data)
    merged["messages"] = {**DEFAULT_VOICE_CONFIG["messages"], **data.get("messages", {})}
    merged["gtts_lang_map"] = {**DEFAULT_VOICE_CONFIG["gtts_lang_map"], **data.get("gtts_lang_map", {})}
    return merged


def save_voice_config(updated: dict) -> dict:
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    CONFIG_PATH.write_text(
        json.dumps(updated, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return updated


if __name__ == "__main__":
    cfg = save_voice_config(DEFAULT_VOICE_CONFIG)
    print(f"Wrote clean UTF-8 config to: {CONFIG_PATH}")
    print(f"Active language: {cfg['language']}")