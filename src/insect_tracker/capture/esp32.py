import http.client
import time
import urllib.request

import cv2
import numpy as np

from .base import Frame, FrameSource


class Esp32Source(FrameSource):
    """Holt Einzelbilder von einer ESP32-Kamera (siehe firmware/esp32cam).

    Pro Frame wird ein neues JPEG abgerufen. Dadurch staut sich nichts auf,
    wenn die Erkennung langsamer ist als die Kamera. Fällt das WLAN kurz aus,
    wird erneut versucht; erst nach `max_failures` Fehlern in Folge bricht
    der Lauf ab.
    """

    def __init__(
        self,
        url: str,
        interval: float = 1.0,
        timeout: float = 10.0,
        retry_delay: float = 2.0,
        max_failures: int = 150,
    ):
        self._url = url
        self._interval = interval
        self._timeout = timeout
        self._retry_delay = retry_delay
        self._max_failures = max_failures
        self._frame_index = 0
        self._last_request = 0.0

    def _fetch(self) -> np.ndarray:
        with urllib.request.urlopen(self._url, timeout=self._timeout) as response:
            data = response.read()
        image = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR) if data else None
        if image is None:
            raise ValueError("Antwort ist kein lesbares Bild")
        return image

    def __next__(self) -> Frame:
        wait = self._interval - (time.monotonic() - self._last_request)
        if wait > 0:
            time.sleep(wait)

        for failure in range(1, self._max_failures + 1):
            self._last_request = time.monotonic()
            try:
                image = self._fetch()
                break
            except (OSError, ValueError, http.client.HTTPException) as exc:
                if failure == self._max_failures:
                    raise RuntimeError(f"Kamera nicht erreichbar: {self._url} ({exc})") from exc
                print(f"Kamera antwortet nicht ({exc}), neuer Versuch {failure}/{self._max_failures}")
                time.sleep(self._retry_delay)

        frame = Frame(image=image, timestamp=time.time(), frame_index=self._frame_index)
        self._frame_index += 1
        return frame

    def close(self) -> None:
        pass
