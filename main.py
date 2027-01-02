import time
from src.config_loader import load_config
from src.input_module import SensorReader
from src.logger_module import EventLogger
from src.detectors.c5_light_empty_room import C5LightEmptyRoomDetector
from src.output_oled import OledDisplay


def main() -> None:
    config = load_config("config.yaml")
    interval = config["system"]["sample_interval_sec"]
    reader = SensorReader(config)
    logger = EventLogger(config["system"]["log_file"])
    detector = C5LightEmptyRoomDetector(config)
    oled = OledDisplay(addr=0x3C)

    oled.show_status("AmbientSense", "Monitoring...")
    print("AmbientSense Lilac started (Ctrl+C to stop)...")
    try:
        while True:
            sample = reader.read()
            print(f"[SAMPLE] {sample}")
            event = detector.process(sample)
            if event:
                logger.log_event(event)
                oled.show_event(event)
                print(f"[EVENT TRIGGERED] {event}")
            time.sleep(interval)
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        oled.clear()


if __name__ == "__main__":
    main()
