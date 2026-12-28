from datetime import datetime


class C5LightEmptyRoomDetector:
    """Detects C5: Light left on in an empty room past empty_room_timeout_sec."""

    def __init__(self, config: dict):
        thresholds = config["thresholds"]
        self.light_threshold = thresholds["light_on_level"]
        self.empty_timeout_sec = thresholds["empty_room_timeout_sec"]
        self.event_meta = config["events"]["C5"]
        self._last_motion_time: datetime | None = None
        self._triggered = False

    def process(self, sample: dict) -> dict | None:
        ts = datetime.fromisoformat(sample["timestamp"])
        motion = sample["pir_motion"]
        light_on = sample["light_level"] >= self.light_threshold

        if motion:
            self._last_motion_time = ts
            self._triggered = False
            return None

        if self._last_motion_time is None:
            self._last_motion_time = ts
            return None

        elapsed = (ts - self._last_motion_time).total_seconds()
        if light_on and elapsed >= self.empty_timeout_sec and not self._triggered:
            self._triggered = True
            return {
                "event_id": "C5",
                "label": self.event_meta["label"],
                "oled_text": self.event_meta["oled_text"],
                "timestamp": sample["timestamp"],
                "empty_duration_sec": round(elapsed, 2),
                "light_level": sample["light_level"],
            }
        return None