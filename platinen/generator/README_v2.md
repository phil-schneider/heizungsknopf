> **Entwurfsstand vom 15. November 2026.** Inzwischen sind beide Platinen gebaut und in Betrieb. Bedienung, Firmware und Anschluss des Displays haben sich seither geändert, es gilt das [README im Hauptordner](../../README.md). `heizungsknopf_v2.yaml` war die alte Grundkonfiguration und ist nicht mehr im Repo. Schaltplan- und Bestückungs-PDF erzeugen `schematic_v2.py` und `mkfab.sh`.

# Heizungs-Knopfsteller v2: Hauptplatine + Bedienteil

Die **Hauptplatine** (70 × 66 mm) sitzt an der Heizung und dreht den Thermostatknopf. Das **Bedienteil** (48 × 62 mm) kommt mit Gehäuse an das Gitter vor dem Ofen. Beide verbindet ein normales Netzwerkkabel (RJ45, 1:1-Patchkabel, bis 3 m). **Kein Crossover-Kabel verwenden.**

## Dateien

| Datei | Zweck |
|---|---|
| `hauptplatine_Gerber.zip`, `bedienteil_Gerber.zip` | Fertigungsdaten, je eine Bestellung bei JLCPCB |
| `*_BOM_JLCPCB.csv`, `*_CPL_JLCPCB.csv` | Stückliste und Bestückungspositionen |
| `Schaltplan_v2.pdf` | Seite 1–2: Hauptplatine, Seite 3: Bedienteil |
| `*_Bestueckung.pdf` | Bestückungsdruck mit Referenzen |
| `*.kicad_pcb` | KiCad-Layouts (KiCad 7 oder neuer) |
| `heizungsknopf_v2.yaml` | ESPHome-Konfiguration für beide Platinen zusammen |
| `vorschau_*.png` | Ansicht der Kupferlagen |

## Was neu ist gegenüber v1 (Hauptplatine)

- **RJ45-Buchse J6** für das Bedienteil. Darüber laufen 3,3 V, I2C-Bus und zwei Taster.
  - Pinbelegung: 1 SCL, 2 GND, 3 SDA, 4 3V3, 5 GND, 6 GND, 7 PLUS, 8 MINUS
- **JST-XH J7** für einen späteren Winkelsensor AS5600: GND · 3V3 · SCL · SDA.
- **Pinbelegung am ESP:**
  - I2C: GPIO4 (SDA) und GPIO21 (SCL), 4,7-k-Pull-ups auf der Hauptplatine
  - Taster: GPIO2 (PLUS) und GPIO8 (MINUS), jeweils mit 1-k-Schutzwiderstand
- **DIAG-Leitung des TMC2209 entfällt.** Sie war nur vorbereitet und wurde für den I2C-Bus gebraucht.
- Alles andere ist wie in v1.

## Bedienteil

- **Taster:** zwei 12-×-12-mm-Taster. Passende runde Tastenkappen gibt es als „12x12 tactile switch cap A24“.
- **Raumsensor:** SHT40 für Temperatur und Luftfeuchte.
- **Display:** Ein **2,42-Zoll-OLED mit I2C und 4 Pins** muss separat gekauft werden (ein paar Franken).
  - Pinfolge GND · VCC · SCL · SDA, Treiber SSD1309
  - Anschluss über 4 Dupont-Kabel (Buchse–Buchse) an J2. So kann das Gehäuse das Display frei positionieren.
  - Wichtig: Kauf ausdrücklich die **I2C-Version mit 4 Pins**. Module mit 7 Pins sind ab Werk auf SPI eingestellt und müssten umgelötet werden.
- **Hinweis zum Raumsensor:** Direkt am Gitter vor dem Ofen misst der SHT40 im Heizbetrieb zu warm. Für die Anzeige ist das in Ordnung. Für eine Regelung nimm besser einen Raumsensor weiter weg.

## Bedienung (ESPHome)

- **Kurzer Druck auf PLUS oder MINUS:** Heizstufe ±1 (✱, 1 … 7). Das Display zeigt die neue Stufe sofort an.
- **MINUS 2 Sekunden halten:** Referenzfahrt.
- **Display:** Es geht nach 60 s ohne Bedienung aus, das schont das OLED. Der erste Tastendruck weckt es nur, die Stufe ändert sich dabei nicht.
- **Anzeige:** links gross die Stufe (`*` = nur Zündflamme), rechts Raumtemperatur, Temperatur am Ofenaustritt und ob der Brenner läuft.
- **Ohne WLAN:** Die Bedienung funktioniert auch ohne WLAN und ohne Home Assistant.

## Bestellen bei JLCPCB

Für jede Platine einzeln:

1. Gerber-ZIP hochladen. Standardwerte übernehmen: 2 Lagen, 1,6 mm.
2. **PCB Assembly** einschalten und BOM und CPL hochladen.
3. In der Vorschau die Drehung prüfen:
   - Hauptplatine: U2 (Pin-1-Punkt), U1, D1, C1, LEDs, J2, J6
   - Bedienteil: U1 SHT40, J1
4. Die Durchsteckteile kosten bei JLC extra:
   - Hauptplatine: Stecker, RJ45, Spannungswandler
   - Bedienteil: Taster, RJ45, Stiftleiste
   - Du kannst sie in der BOM abwählen und selbst einlöten.
5. Ist die RJ45-Buchse 54602-908LF (C2847314) gerade nicht lieferbar, wähl eine andere ungeschirmte 8P8C-Buchse mit gleichem Footprint (Amphenol 54602-x08) oder lös sie selbst ein.

## Prüfstand

- Beide Layouts haben die KiCad-Designprüfung **ohne Fehler und ohne offene Verbindungen** bestanden. Die Netze stimmen mit dem Schaltplan überein, BOM und CPL passen zueinander.
- Die ESPHome-Konfiguration wurde mit ESPHome 2026.10 als gültig erkannt. Kompiliert wurde sie nicht. Für den Test der Konfiguration habe ich eine lokale Schrift statt Google Fonts verwendet.
- Für 2,42-Zoll-Displays mit SSD1309 nutzt die Konfiguration das Modell „SSD1306 128x64“, weil ESPHome kein eigenes SSD1309-Modell kennt. Bleibt das Display dunkel, ist das der erste Punkt zum Prüfen.
- **Gebaut und getestet ist noch nichts.** Bestell zuerst eine kleine Menge als Prototyp.
