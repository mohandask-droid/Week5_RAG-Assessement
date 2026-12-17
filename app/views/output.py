"""Prints task output on screen AND saves it to outputs/<name>.txt for the trainer."""
from app.config import settings


class Output:
    def __init__(self, filename):
        settings.OUTPUT_DIR.mkdir(exist_ok=True)
        self.path = settings.OUTPUT_DIR / filename
        self.path.write_text("", encoding="utf-8")

    def __call__(self, line=""):
        print(line, flush=True)
        with self.path.open("a", encoding="utf-8") as f:
            f.write(str(line) + "\n")
