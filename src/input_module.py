from datetime import datetime, timezone


class SensorReader:
    """Reads PIR and light sensors (mocked on PC, GPIO-ready for Raspberry Pi)."""

    def __init__(self, config: dict):
        self.use_mock = config["system"].get("use_mock", True)
        self._tick = 0

    def read(self) -> dict:
        timestamp = datetime.now(timezone.utc).isoformat()
        if self.use_mock:
            return self._read_mock(timestamp)
        raise NotImplementedError("Real GPIO reading not enabled yet. Set use_mock: true.")

    def _read_mock(self, timestamp: str) -> dict:
        """Simulates: 2 ticks with person in room, then room empty with light left on."""
        self._tick += 1
        motion = self._tick <= 2
        light_level = 0.85  # Light stays ON
        return {
            "timestamp": timestamp,
            "pir_motion": motion,
            "light_level": light_level,
        }