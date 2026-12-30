import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import cv2
import numpy as np
import pytest

from insect_tracker.capture.esp32 import Esp32Source
from insect_tracker.detection.base import Detection, Detector
from insect_tracker.pipeline import Pipeline
from insect_tracker.storage.db import get_species_counts, init_db
from insect_tracker.tracking.tracker import IOUTracker

JPEG = cv2.imencode(".jpg", np.zeros((1200, 1600, 3), np.uint8))[1].tobytes()


@pytest.fixture
def camera():
    """Kleiner HTTP-Server, der sich wie die ESP32-Kamera verhält."""
    answers: list[bytes | None] = []  # None = Fehler, leer = liefert immer ein Bild

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            body = answers.pop(0) if answers else JPEG
            self.send_response(503 if body is None else 200)
            self.end_headers()
            self.wfile.write(body or b"")

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}/capture", answers
    server.shutdown()


def test_source_reads_image_and_retries(camera) -> None:
    url, answers = camera
    answers.extend([None, b"kaputt"])
    source = Esp32Source(url, interval=0, retry_delay=0)
    assert next(source).image.shape == (1200, 1600, 3)


def test_source_gives_up_after_max_failures(camera) -> None:
    url, answers = camera
    answers.extend([None, None])
    with pytest.raises(RuntimeError):
        next(Esp32Source(url, interval=0, retry_delay=0, max_failures=2))


class OnceDetector(Detector):
    """Sieht nur im ersten Bild eine Biene."""

    def __init__(self):
        self.calls = 0

    def detect(self, image):
        self.calls += 1
        return [Detection("Honigbiene", 0.9, (10, 10, 30, 30))] if self.calls == 1 else []


class Limited(Esp32Source):
    def __next__(self):
        if self._frame_index == 3:
            raise StopIteration
        return super().__next__()


def test_pipeline_counts_each_visit_once_per_camera(camera, tmp_path) -> None:
    url, _ = camera
    db = tmp_path / "s.db"
    # zwei Kameras, eine davon nach einem Neustart ein zweites Mal
    for name in ("bluete", "hotel", "bluete"):
        Pipeline(Limited(url, interval=0), OnceDetector(), IOUTracker(), str(db), name).run()

    conn = init_db(db)
    assert get_species_counts(conn) == [{"species": "Honigbiene", "track_count": 3, "sighting_count": 3}]
    conn.close()
