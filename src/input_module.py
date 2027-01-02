from datetime import datetime, timezone


class SensorReader:
    """Reads PIR (GPIO), HC-SR04 (ultrasonic), and VEML7700 (I2C) sensors, or mocked data on PC."""

    def __init__(self, config: dict):
        self.use_mock = config["system"].get("use_mock", True)
        self.pir_pin = config["pins"].get("pir", 17)
        self.trig_pin = config["pins"].get("ultrasonic_trig", 23)
        self.echo_pin = config["pins"].get("ultrasonic_echo", 24)
        self.i2c_bus_id = config["pins"].get("i2c_bus", 1)
        self.veml_addr = config["pins"].get("veml7700_addr", 0x10)
        self._tick = 0

        if not self.use_mock:
            import RPi.GPIO as GPIO
            import smbus2
            from gpiozero import DistanceSensor

            self.GPIO = GPIO
            self.GPIO.setmode(self.GPIO.BCM)
            self.GPIO.setup(self.pir_pin, self.GPIO.IN)

            self.ultrasonic = DistanceSensor(
                echo=self.echo_pin,
                trigger=self.trig_pin,
                max_distance=4.0,
            )

            self.bus = smbus2.SMBus(self.i2c_bus_id)
            # ALS_CONF_0 (0x00): power on, gain 1x, integration time 100ms
            self.bus.write_i2c_block_data(self.veml_addr, 0x00, [0x00, 0x00])

    def read(self) -> dict:
        timestamp = datetime.now(timezone.utc).isoformat()
        if self.use_mock:
            return self._read_mock(timestamp)

        pir_motion = bool(self.GPIO.input(self.pir_pin))
        light_lux = self._read_veml7700_lux()
        distance_cm = round(self.ultrasonic.distance * 100.0, 1)
        return {
            "timestamp": timestamp,
            "pir_motion": pir_motion,
            "light_level": light_lux,
            "distance_cm": distance_cm,
        }

    def _read_veml7700_lux(self) -> float:
        # Register 0x04: ALS high-resolution output data (2 bytes, little-endian)
        data = self.bus.read_i2c_block_data(self.veml_addr, 0x04, 2)
        raw = (data[1] << 8) | data[0]
        # Resolution factor for Gain=1x, IT=100ms is 0.0576 lux/count
        return round(raw * 0.0576, 2)

    def _read_mock(self, timestamp: str) -> dict:
        self._tick += 1
        motion = self._tick <= 2
        return {
            "timestamp": timestamp,
            "pir_motion": motion,
            "light_level": 85.0,
            "distance_cm": 50.0 if motion else 200.0,
        }

    def cleanup(self) -> None:
        if not self.use_mock:
            self.ultrasonic.close()
            self.bus.close()
            self.GPIO.cleanup()
