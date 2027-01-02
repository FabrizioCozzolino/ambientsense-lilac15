import board
import busio
from PIL import Image, ImageDraw, ImageFont
import adafruit_ssd1306


class OledDisplay:
    def __init__(self, width: int = 128, height: int = 64, addr: int = 0x3C) -> None:
        self.enabled = False
        self.oled = None
        self.font = ImageFont.load_default()
        try:
            i2c = busio.I2C(board.SCL, board.SDA)
            self.oled = adafruit_ssd1306.SSD1306_I2C(width, height, i2c, addr=addr)
            self.oled.fill(0)
            self.oled.show()
            self.enabled = True
        except Exception as exc:
            print(f"[OLED WARN] Display non disponibile: {exc}")

    def show_lines(self, lines: list[str]) -> None:
        if not self.enabled or self.oled is None:
            return
        try:
            image = Image.new("1", (self.oled.width, self.oled.height))
            draw = ImageDraw.Draw(image)
            y = 0
            for line in lines:
                draw.text((0, y), line, font=self.font, fill=255)
                y += 14
            self.oled.image(image)
            self.oled.show()
        except Exception as exc:
            print(f"[OLED WARN] Errore scrittura display: {exc}")

    def show_status(self, title: str = "AmbientSense", detail: str = "Monitoring...") -> None:
        self.show_lines([title, "", detail])

    def show_event(self, event: dict) -> None:
        title = "C5: Light ON"
        line2 = str(event.get("event", event.get("code", "Empty room")))
        lux = event.get("lux") or event.get("light_lux")
        line3 = f"Lux: {lux:.1f}" if isinstance(lux, (int, float)) else ""
        lines = [title, line2]
        if line3:
            lines.append(line3)
        self.show_lines(lines)

    def clear(self) -> None:
        if not self.enabled or self.oled is None:
            return
        try:
            self.oled.fill(0)
            self.oled.show()
        except Exception:
            pass
