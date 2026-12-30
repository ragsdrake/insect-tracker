# Hi, ich bin Tim 👋

Lehramtsstudent (Biologie & Technik, PH Karlsruhe, Bachelor voraussichtlich Februar 2027),
nebenbei CAD Designer und Werkstudent. CAD: FreeCAD im Beruf; Fusion 360, Onshape und Tinkercad im
Studium. Mich interessiert, wo Technik, Daten und Natur zusammenkommen. Hier lege ich meine
Python-Projekte ab; das aktuelle ist der **Insekten-Tracker**.

**Kontakt:** tim.staengle55@gmail.com

---

# Insekten-Tracker

Zählen, welche Insekten welche Blüten besuchen, ohne daneben zu sitzen. Unterschieden werden
**Honigbiene, Hummel und Sonstige** (Wespen zählen zu Sonstige). Eine Bestimmung bis zur Art ist mit
Gartenvideos nicht das Ziel.

**Stand:** Prototyp. Kamera, Erkennung, Tracking, SQLite und Dashboard sind umgesetzt. Das eigene
Erkennungsmodell (YOLOv8 Nano) ist in Arbeit. Die ESP32-Kamera ist neu: Firmware und Abfrage sind
geschrieben, auf echter Hardware aber noch nicht getestet.

**Technik:** Python, Ultralytics YOLO, FastAPI, SQLite, pytest, ESP32-CAM, Raspberry Pi (Picamera2).

Modular aufgebaut, damit dieselbe Pipeline mit verschiedenen Kameras und Rechnern läuft:

- **ESP32-Kameras** (nur Aufnahme, erkannt wird auf dem abfragenden Rechner)
- **Raspberry Pi / Embedded** (Pi-Kameramodul, dauerhafter Betrieb im Feld)
- **PC/Laptop** (Webcam, lokale Entwicklung/Tests)
- **Server** (Video-Uploads über das Dashboard, nachträgliche Analyse)

## Architektur

```
Frame-Quelle  ->  Detektor  ->  Tracker  ->  Speicherung (SQLite)  ->  Dashboard (FastAPI)
(capture/)        (detection/)  (tracking/)  (storage/)                (api/)
```

- `capture/` – `FrameSource`-Schnittstelle mit Implementierungen für Webcam,
  Pi-Kamera, ESP32-Kamera und Videodatei. Austauschbar über `configs/default.yaml` (`source.type`).
- `detection/` – `Detector`-Schnittstelle, aktuell ein YOLO-Wrapper (Ultralytics).
- `tracking/` – einfacher, abhängigkeitsfreier IOU-Tracker, der Erkennungen über
  Frames hinweg zu Tracks mit stabiler ID zusammenführt (austauschbar gegen
  ByteTrack/DeepSORT, ohne die Pipeline anzufassen).
- `storage/` – SQLite-Persistenz der Sichtungen (`sightings`-Tabelle).
- `pipeline.py` – verbindet die Schichten zu einem Lauf.
- `api/` – FastAPI-Dashboard (Live-Artenverteilung, letzte Sichtungen, Video-Upload).

### Wichtiger Hinweis zum Erkennungsmodell

Im Repo sind nur die allgemeinen COCO-Gewichte (`yolov8n.pt`) als Platzhalter eingetragen. Sie
**unterscheiden weder Honigbiene noch Hummel**. Das eigene Modell liegt getrennt, Daten und Gewichte
gehören nicht ins Repo. Zum Einbinden die Datei z. B. als `models/beecam.pt` ablegen und in
`configs/default.yaml` unter `detector.weights` eintragen.

Insekten sind im Bild oft nur wenige Pixel groß. Deshalb lässt sich die Bildgröße bei der Erkennung
über `detector.imgsz` einstellen; kleine Werte sind schneller, übersehen aber mehr.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

### ESP32-Kamera an Blüte oder Bienenhotel

Ausgelegt für das AI-Thinker ESP32-CAM mit OV2640.

1. `firmware/esp32cam/secrets.example.h` nach `secrets.h` kopieren und WLAN sowie Kameranamen
   eintragen.
2. `firmware/esp32cam/esp32cam.ino` in der Arduino IDE öffnen (Boardpaket "esp32", Board
   "AI Thinker ESP32-CAM") und hochladen.
3. Im Browser `http://beecam1.local/capture` öffnen: Es erscheint ein Standbild.
4. Auf dem Rechner starten, pro Kamera ein Prozess mit eigenem Namen:

```bash
insect-tracker --source esp32 --url http://beecam1.local/capture --name lavendel
```

Unter diesem Namen werden die Sichtungen gespeichert. So bleibt unterscheidbar, welche Blüte
besucht wurde. Standard ist ein Bild pro Sekunde (`source.interval`). Schnell fliegende Insekten
können dabei mehrfach gezählt werden oder durchrutschen.

### PC/Laptop mit Webcam

```bash
insect-tracker --source webcam
```

### Raspberry Pi mit Kameramodul

```bash
sudo apt install -y python3-picamera2
pip install -e ".[pi]"
insect-tracker --source picamera
```

### Server (Video-Upload über Dashboard)

```bash
insect-tracker-api
# Dashboard unter http://localhost:8000 öffnen und Video hochladen
```

Videodateien lassen sich auch direkt per CLI verarbeiten:

```bash
insect-tracker --source video_file --video-path pfad/zum/video.mp4
```

## Dashboard

`insect-tracker-api` startet das Web-Dashboard (Artenverteilung als Chart,
Tabelle der letzten Sichtungen, Video-Upload-Formular) unter
`http://localhost:8000`.

## Tests

```bash
pytest
```

## Roadmap

- [ ] Eigenes Modell (Honigbiene, Hummel, Sonstige) auf Einzelbildern aus Gartenvideos trainieren und prüfen
- [ ] ESP32-Kameras an Blüten und am Bienenhotel aufbauen (Software vorbereitet, Test auf Hardware offen)
- [ ] Hintergrund-Queue für Video-Uploads (statt synchroner Verarbeitung)
- [ ] Robusterer Tracker (ByteTrack/DeepSORT) als Alternative zum IOU-Tracker
- [ ] Live-Video-Stream im Dashboard (nicht nur Statistiken)
- [ ] Export von Sichtungsdaten (CSV/JSON)

## Optionale Erweiterungen: weitere Insektengruppen

Für das Ziel oben nicht nötig. Die Skripte bleiben für spätere Versuche erhalten.

### Schädlinge (IP102)

[IP102](https://github.com/xpwu95/IP102) ist nur ein Bild-Datensatz, kein fertiges Modell.

1. **Datensatz herunterladen** (manuell): Du brauchst die **Detection**-Variante (PASCAL-VOC-Format
   mit Bounding-Boxen), verteilt über Google Drive/Baidu Pan.
2. **Archive entpacken:**

   ```bash
   cd IP102/Detection/VOC2007
   tar -xf Annotations.tar
   tar -xf JPEGImages.tar
   ```

3. **In YOLO-Format konvertieren** (nur Python-Standardbibliothek):

   ```bash
   python3 scripts/prepare_ip102.py \
     --input-dir /pfad/zu/IP102/Detection/VOC2007 \
     --output-dir data/ip102_yolo
   ```

4. **Trainieren** (Stunden bis Tage auf der CPU):

   ```bash
   scripts/train_ip102.sh data/ip102_yolo/ip102.yaml 100 640
   ```

Ein so trainiertes Modell kennt nur die IP102-Schädlingsarten.

### Schmetterlinge und Motten

`scripts/prepare_lepidoptera.py` und `scripts/train_lepidoptera.sh`; Hinweise zu den Daten stehen im
Kopf des Konvertierungsskripts.
