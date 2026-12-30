# Hinweise für Claude

Diese Datei hält fest, wie das Projekt überall beschrieben wird. Beim Arbeiten im Repo bitte
README, Code-Kommentare und Roadmap daran angleichen.

## Einheitliche Angaben

- **Zweck:** zählen, welche Insekten welche Blüten besuchen, ohne daneben zu sitzen.
- **Klassen:** Honigbiene, Hummel, Sonstige. Wespen sind keine eigene Klasse, sie fallen unter
  Sonstige. Eine Bestimmung bis zur Art ist mit Gartenvideos nicht das Ziel.
- **Modell:** YOLOv8 Nano, selbst trainiert auf von Hand markierten Einzelbildern aus eigenen
  Gartenvideos. Das Training läuft auf dem eigenen PC, Daten und Gewichte liegen nicht im Repo.
- **Stand:** Prototyp. Kamera, Erkennung, Tracking, SQLite und Dashboard sind umgesetzt.
- **Nächster Schritt:** kleine Kameras mit ESP32 an Blüten und am Bienenhotel.
- **Kontakt:** tim.staengle55@gmail.com

## Noch anzupassen

- [ ] Zuerst auf dem PC prüfen: Gibt es das trainierte Modell (`best.pt`), und welche Klassen und
      Messwerte hat es? Nur Zahlen ins README schreiben, die im Trainingslauf stehen. Weicht das
      Modell von den Angaben oben ab, zuerst Tim fragen und dann diese Datei berichtigen.
      (30.12.2026: auf dem MacBook nur IP102-Testläufe gefunden, kein Modell mit diesen Klassen.)
- [x] `README.md`, Abschnitt "Stand": Der Satz, dass es noch kein eigenes Modell gibt, ist veraltet.
- [x] `README.md`, "Wichtiger Hinweis zum Erkennungsmodell": klarstellen, dass im Repo nur die
      COCO-Gewichte als Platzhalter eingetragen sind und das eigene Modell getrennt liegt.
- [x] `README.md`, IP102 und Schmetterlinge: als optionale Erweiterung beschreiben, nicht als
      einzigen Weg zum eigenen Modell.
- [x] `README.md`, Roadmap: ersten Punkt anpassen, ESP32-Kameras ergänzen.
- [x] `README.md`, Kontakt: alte Mailadresse durch die oben ersetzen.
- [x] CAD-Programme im README: FreeCAD im Beruf; Fusion 360, Onshape und Tinkercad im Studium.
- [x] Profil-Repo `ragsdrake/ragsdrake`: dieselben Angaben zu Modell, Kontakt und CAD übernehmen.

## Regeln

- Nichts größer darstellen, als es ist. Was in Arbeit ist, bleibt "in Arbeit".
- Keine Videos, Bilder oder Zugangsdaten ins Repo laden.
- Erledigte Punkte oben abhaken.
