"""Screen capture utilities using mss and Pillow."""
from io import BytesIO
import time
from PIL import Image
import mss


def capture_screen_jpeg(quality=60):
    """Capture the primary monitor and return JPEG bytes.

    quality: JPEG quality 1-95
    """
    with mss.mss() as sct:
        monitor = sct.monitors[1]
        img = sct.grab(monitor)
        # convert to PIL Image
        im = Image.frombytes("RGB", img.size, img.rgb)
        buf = BytesIO()
        im.save(buf, format="JPEG", quality=int(quality))
        return buf.getvalue()


def demo_capture_and_save(path="capture_demo.jpg", quality=60):
    data = capture_screen_jpeg(quality=quality)
    with open(path, "wb") as f:
        f.write(data)


if __name__ == "__main__":
    # simple manual test
    demo_capture_and_save()
