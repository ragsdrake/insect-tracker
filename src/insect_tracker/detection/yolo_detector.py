import numpy as np
from ultralytics import YOLO

from .base import Detection, Detector


class YoloDetector(Detector):
    """YOLO-basierter Detektor.

    Die COCO-Gewichte (yolov8n.pt) sind nur ein lauffähiger Platzhalter und
    unterscheiden weder Honigbiene noch Hummel. Das eigene Modell (Klassen
    Honigbiene, Hummel, Sonstige) liegt nicht im Repo und wird über
    `weights` eingebunden. `imgsz` ist die Bildgröße bei der Erkennung:
    Insekten sind im Bild klein und gehen beim Verkleinern leicht verloren.
    """

    def __init__(
        self,
        weights: str = "yolov8n.pt",
        confidence: float = 0.35,
        device: str = "cpu",
        imgsz: int = 640,
    ):
        self._model = YOLO(weights)
        self._confidence = confidence
        self._device = device
        self._imgsz = imgsz

    def detect(self, image: np.ndarray) -> list[Detection]:
        results = self._model.predict(image, conf=self._confidence, device=self._device, imgsz=self._imgsz, verbose=False)
        detections: list[Detection] = []
        for result in results:
            names = result.names
            for box in result.boxes:
                x1, y1, x2, y2 = (float(v) for v in box.xyxy[0].tolist())
                label = names[int(box.cls[0])]
                confidence = float(box.conf[0])
                detections.append(Detection(label=label, confidence=confidence, bbox=(x1, y1, x2, y2)))
        return detections
