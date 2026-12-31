# Heizungsknopf – alter Gasofen, neu mit Wochenplan, Display und App

**Ein kleiner Motor dreht den Thermostatknopf eines alten Gasofens: nach Wochenplan, per Handy oder per Tastendruck.** Der Aufsatz wird nur auf den vorhandenen Drehknopf gesteckt. Am Gasofen selbst wird nichts umgebaut, und zieht man ihn ab, ist alles wie vorher.

Hier liegt alles, um das Gerät selbst zu bauen: Platinen, 3D-Druckdateien, Firmware, Einkaufsliste und Anleitung.

<table>
  <tr>
    <td align="center" valign="top" width="50%"><img src="bilder/gasofen.jpg" alt="Das Gasventil des Ofens mit dem Drehknopf ✱ und 1 bis 7, ohne Aufsatz"></td>
    <td align="center" valign="top" width="50%"><img src="bilder/gasofen_mit_aufsatz.jpg" alt="Derselbe Ofen mit dem Motoraufsatz auf dem Drehknopf: Kappe mit den Stufen 1 bis 7, Zahnräder und Motor"></td>
  </tr>
  <tr>
    <td align="center"><em>Vorher: Drehen von Hand</em></td>
    <td align="center"><em>Nachher: Der Motor dreht</em></td>
  </tr>
  <tr>
    <td align="center" valign="top" width="50%"><img src="bilder/bedienteil_am_ofen.jpg" alt="Bedienteil am Ofengitter: Display mit Stufe 5, 19,6 Grad, 54 Prozent Luftfeuchte und dem nächsten Wechsel um 21:00 auf Stufe 3, darunter die Tasten Plus und Minus"></td>
    <td align="center" valign="top" width="50%"><img src="bilder/app.jpg" alt="Weboberfläche auf dem Handy: links Anzeige, Modus, Stufe und Boost, rechts der Wochenplan"></td>
  </tr>
  <tr>
    <td align="center"><em>Display und Tasten am Ofen</em></td>
    <td align="center"><em>Die App im Browser (Beispieldaten)</em></td>
  </tr>
</table>

## Was kann man damit machen?

- **Nach Plan heizen:** Morgens ist es schon warm, nachts wird heruntergedreht. Jeder Wochentag hat seinen eigenen Plan mit bis zu 6 Wechseln. Ganze Wochenpläne lassen sich speichern, z. B. „Normal“ und „Ferien“.
- **Vom Handy oder PC aus steuern:** Das Gerät hat eine eigene Webseite im Heimnetz. Es braucht keine App aus dem Store, kein Konto, keine Cloud und kein Home Assistant.
- **Am Ofen bedienen:** Zwei Tasten verstellen die Stufe. Das Display zeigt Stufe, Raumtemperatur, Luftfeuchte, Uhrzeit und den nächsten Wechsel.
- **Boost:** für eine Weile wärmer, danach geht es von selbst zurück.
- **Urlaub:** niedrige Stufe bis zum Rückkehrtag.
- **Nachsehen, was war:** Temperatur, Stufen und Brennerzeit der letzten 14 Tage als Diagramm (Brennerzeit nur mit Ofenfühler).

**Was es nicht kann:** Es zündet den Ofen nicht und schaltet ihn nicht ganz aus. Es stellt nur den Knopf zwischen 1 und 7. Die Temperatur regelt weiter der Thermostat des Ofens.

## Passt das an meinen Ofen?

Gebaut und ausgemessen ist es für **einen** Gas-Raumheizer mit dem Ventil **SIT 710 Minisit**. Hat dein Ofen dasselbe Ventil, vergleiche die Maße in [Schritt 1](#schritt-1-prüfen-ob-der-eigene-ofen-passt). Bei einem anderen Knopf müssen die Druckteile angepasst werden, die CAD-Dateien liegen bei. Bitte vorher auch die Hinweise zur [Sicherheit](#sicherheit) lesen.

## Was braucht man zum Nachbauen?

| Was | Woher |
|---|---|
| 2 Platinen | fertig bestückt bestellen, die Dateien liegen bei ([Schritt 2](#schritt-2-platinen-bestellen-fertig-bestückt-z-b-bei-jlcpcb)) |
| Druckteile aus ASA | eigener 3D-Drucker oder Druckdienst ([Schritt 3](#schritt-3-druckteile-bestellen)) |
| Motor, Display, Netzteil, Kabel, Schrauben | [Einkaufsliste](#schritt-4-einkaufsliste-für-die-übrigen-teile) |
| Lötkolben | für wenige Lötstellen und die Gewindeeinsätze |
| PC mit USB | zum ersten Aufspielen der Firmware, spätere Updates gehen im Browser ([Schritt 6](#schritt-6-firmware-aufspielen)) |

**Kosten:** Platinen und Kleinteile gibt es nur in Mindestmengen, sie reichen für 2 bis 5 Geräte. Am meisten lohnt es sich deshalb, gemeinsam zu bauen:

- **rund 170 € pro Gerät**, wenn man zwei baut und die Teile drucken lässt
- **rund 110 € pro Gerät** plus Filament, wenn man zwei baut und selbst druckt

Gerechnet mit Preisen vom November 2026, mit Versand, ohne Netzteil und Patchkabel. Wer nur ein Gerät baut, zahlt mehr, hat dann aber Platinen, Schrauben und Gewindeeinsätze übrig.

➡️ **[Zur Anleitung Schritt für Schritt](#nachbauen-schritt-für-schritt)** (nachbauen) · **[Zur Bedienungsanleitung](anleitung/README.md)** (benutzen)

## Stand (30. Dezember 2026)

| Teil | Stand |
|---|---|
| Platinen, Motoraufsatz, Bedienteil | ✅ gebaut und in Betrieb |
| Firmware | ✅ Version 1.13.0 läuft am Ofen ([alle Versionen](firmware/VERSIONEN.md)) |
| Funk-Thermometer ThermoPro TP357S (optional) | 🔄 Firmware fertig, noch nicht am Gerät bestätigt |
| Winkelsensor AS5600 (optional) | 🔄 Firmware und Druckteile fertig, noch nicht eingebaut |

Was noch fehlt, steht unter [Offene Punkte](#offene-punkte).

---

## Inhalt

1. [Was kann man damit machen?](#was-kann-man-damit-machen)
2. [Passt das an meinen Ofen?](#passt-das-an-meinen-ofen)
3. [Was braucht man zum Nachbauen?](#was-braucht-man-zum-nachbauen)
4. [Warum gibt es dieses Projekt?](#warum-gibt-es-dieses-projekt)
5. [Wie alles zusammenhängt](#wie-alles-zusammenhängt)
6. [Was liegt in diesem Repository?](#was-liegt-in-diesem-repository)
7. [Wie die einzelnen Teile funktionieren](#wie-die-einzelnen-teile-funktionieren)
8. [Nachbauen Schritt für Schritt](#nachbauen-schritt-für-schritt)
9. [Zugriff von unterwegs](#zugriff-von-unterwegs)
10. [Sicherheit](#sicherheit)
11. [Offene Punkte](#offene-punkte)
12. [Ideen für Verbesserungen](#ideen-für-verbesserungen)
13. [Begriffe kurz erklärt](#begriffe-kurz-erklärt)
14. [Lizenz](#lizenz)

---

## Warum gibt es dieses Projekt?

Viele ältere Gas-Raumheizer (Gasöfen, Konvektoren) haben nur einen Drehknopf am Gasventil: ✱ für die Zündflamme und 1 bis 7 für die Temperatur. Eine Uhr oder einen Zeitplan gibt es nicht. Wer morgens in ein warmes Zimmer kommen will, muss abends den Knopf hochdrehen und heizt die ganze Nacht durch, oder er steht früh auf und dreht von Hand.

Moderne Thermostate kann man an so einen Ofen nicht einfach anschließen, und am Gasventil selbst darf und soll man als Laie nichts umbauen. Der einfachste sichere Weg ist deshalb: **Man lässt den Ofen, wie er ist, und dreht nur den Knopf automatisch**, so wie es ein Mensch auch tun würde.

---

## Wie alles zusammenhängt

Das System besteht aus **drei Baugruppen**, die mit Kabeln verbunden sind:

```mermaid
flowchart LR
    NT["12-V-Netzteil"] --> HP

    subgraph HP["Hauptplatine (im eigenen Gehäuse, neben dem Ofen)"]
        ESP["ESP32-C3<br/>WLAN, Uhr, Wochenplan"]
        TMC["TMC2209<br/>Motortreiber"]
        ESP --> TMC
    end

    BT["Bedienteil (an der Gittertür)<br/>Display · Tasten + und − · Raumtemperatur"]
    HP <-->|"normales Netzwerkkabel<br/>(RJ45, 1:1)"| BT

    TMC -->|"Motorkabel, 4 Adern"| MA

    subgraph MA["Motoraufsatz (auf dem Drehknopf)"]
        M["Schrittmotor NEMA17"] --> R["Ritzel"] --> Z["Kappe mit Zahnkranz"] --> K["Original-Drehknopf<br/>am Gasventil"]
    end

    DS["Ofenfühler DS18B20<br/>(optional)"] --> HP
    AS["Winkelsensor AS5600<br/>(optional, misst die Motorwelle)"] -.->|"I2C, J7"| HP
    HANDY["Handy / PC im WLAN"] -.->|"Browser"| ESP
```

Falls das Diagramm nicht angezeigt wird, hier dasselbe als Skizze:

```
  12 V ──► ┌──────────────────┐   Netzwerkkabel   ┌─────────────────────┐
           │  HAUPTPLATINE    │◄─────────────────►│  BEDIENTEIL         │
 WLAN ◄──► │  ESP32-C3        │   (RJ45, 1:1)     │  Display, + / −,    │
           │  Motortreiber    │                   │  Temperatursensor   │
           └────────┬─────────┘                   └─────────────────────┘
                    │ Motorkabel (4 Adern)
                    ▼
           ┌──────────────────┐
           │  MOTORAUFSATZ    │   Motor ─► Ritzel ─► Zahnkranz-Kappe ─► Drehknopf
           └──────────────────┘
```

**So läuft es im Alltag ab:** Die Hauptplatine kennt die Uhrzeit (aus dem Internet) und den Wochenplan. Ist es Zeit für eine neue Stufe, dreht der Motor über zwei Zahnräder den Knopf auf die richtige Position. Das Display am Bedienteil zeigt die aktuelle Stufe, die Raumtemperatur und den nächsten Wechsel. Drückt man + oder −, dreht der Knopf sofort weiter, und das Gerät schaltet auf **Manuell**: Die Stufe bleibt, bis man den Wochenplan im Menü oder im Browser wieder einschaltet. Stellt man die Stufe im Browser um, gilt sie nur bis zum nächsten Eintrag im Wochenplan. Dasselbe gilt mit dem optionalen Winkelsensor, wenn man den Knopf (an der Kappe) von Hand dreht.

---

## Was liegt in diesem Repository?

| Ordner | Inhalt | Wofür? |
|---|---|---|
| [`platinen/hauptplatine/`](platinen/hauptplatine) | `hauptplatine_Gerber.zip`, `hauptplatine_BOM_JLCPCB.csv`, `hauptplatine_CPL_JLCPCB.csv`, `hauptplatine.kicad_pcb` | Hauptplatine bestellen (fertig bestückt) oder in KiCad ansehen |
| [`platinen/bedienteil/`](platinen/bedienteil) | dieselben vier Dateien für das Bedienteil | Bedienplatine bestellen |
| [`platinen/generator/`](platinen/generator) | Python-Skripte für KiCad (`design_main.py`, `design_panel.py`, `build.py`, `route.py` …) und die Beschreibung des Entwurfs | Platinen neu erzeugen oder ändern (Pfade in den Skripten anpassen) |
| [`3d-druck/stl/`](3d-druck/stl) | 12 STL-Dateien + `display_testrahmen.stl`, Kappe v0.4 (2 Dateien für zweifarbigen Druck), 2 Teile für den Winkelsensor | Gehäuse und Motoraufsatz drucken (selbst oder beim Druckdienst); Bedienteil-Gehäuse in Version 0.4. Im Unterordner [`bedienteil_v05/`](3d-druck/stl/bedienteil_v05) das kleinere Gehäuse v0.5b, sein Probedruck und die Kabelabdeckung, in [`kabelhalter/`](3d-druck/stl/kabelhalter) die Kabelhalter |
| [`3d-druck/step/`](3d-druck/step) | dieselben Teile als STEP | Teile in einem CAD-Programm ansehen oder anpassen |
| [`3d-druck/cad/`](3d-druck/cad) | `bedienteil_gehaeuse.py`, `bedienteil_gehaeuse_v05.py`, `motoraufsatz.py`, `motoraufsatz_sensor.py`, `hauptplatine_gehaeuse.py`, `kabelabdeckung.py`, `kabelhalter.py`, `kabelhalter_binder.py`; dazu `bambu_projekt.py`, `export_web_v05.py`, `zrender.py` und `render_*.py` | CadQuery-Skripte für alle Druckteile (Bedienteil, Motoraufsatz und Winkelsensor prüfen auch auf Überschneidungen), Projektdateien für Bambu Studio und Vorschaubilder |
| [`montage/`](montage) | 11 Montagebilder (PNG) und alle zusammen als PDF | Wo welche Gewindeeinsätze, Schrauben und Gewindestifte hinkommen |
| [`anleitung/`](anleitung) | [Kurzanleitung](anleitung/kurzanleitung.md) (auch als [PDF](anleitung/kurzanleitung.pdf)), [Bedienung am Display](anleitung/display.md), [Bedienung im Browser](anleitung/webseite.md) | Das fertige Gerät bedienen, ohne Technik |
| [`firmware/`](firmware) | `heizung.yaml`, `heizung_logik.h`, `heizung_ui.js`, `secrets.example.yaml` | Software für den ESP32 (ESPHome) |
| [`firmware/test/`](firmware/test) | `as5600_sim.cpp`, `as5600_extract.py`, `modus_test.cpp`, `modus_extract.py`, `funk_test.cpp`, `funk_extract.py`, `verlauf_test.cpp`, `vorlage_test.cpp`, `vorlage_extract.py`, `mock_geraet.py`, `test_sicherung.py`, `test_vorlagen.py` | Tests am PC: Winkelsensor, Modus Wochenplan / Manuell und Funk-Thermometer (nehmen den Code direkt aus `heizung.yaml`), Verlauf; simuliertes Gerät und Browsertest für die Weboberfläche. Aufruf jeweils im Dateikopf |
| [`firmware/vorschau/`](firmware/vorschau) | `oled_vorschau.py`, `webapp_screenshots.py`, `kurzanleitung_pdf.py` | Bilder von Display und Weboberfläche für die Bedienungsanleitung (Stand 1.14.0) und das PDF der Kurzanleitung |
| [`bilder/`](bilder) | Vorschaubilder der Platinen und Druckteile | für diese Anleitung |

Was die Dateiendungen bedeuten, steht unten unter [Begriffe kurz erklärt](#begriffe-kurz-erklärt).

---

## Wie die einzelnen Teile funktionieren

### 1. Der Motoraufsatz: Wie der Knopf gedreht wird

Der Ofen hat ein Gasventil vom Typ **SIT 710 Minisit ECO**. Sein Drehknopf (Ø 35,7 mm, 19,4 mm hoch, 16 kleine Rippen am Rand) dreht von ✱ bis 7 um etwa **295°**, an beiden Enden ist ein fester Anschlag.

Die naheliegende Idee, den Motor einfach oben auf den Knopf zu setzen, passt nicht: Über dem Knopf sind nur **40,5 mm Platz** bis zu einem Querträger. Deshalb wird über Zahnräder gedreht:

```
        Seitenansicht, vereinfacht

     Ritzel ┐      ┌ Zahnkranz an der Kappe
            ▼      ▼
          ┌───┐ ┌───────────┐
          │▓▓▓│ │▓  Kappe  ▓│   ◄─ steckt auf dem Original-Knopf
     ═════╪═══╪═╪═══════════╪══════  Halter (liegt auf der Blende des Ventils)
          │   │ │   Knopf   │
      ┌───┴───┴─┐───────────────────
      │  Motor  │    Blende / Gasventil
      │ NEMA17  │
      └─────────┘
       (hängt vor der Blende)
```

- **Kappe mit Zahnkranz** (`motor_kappe_zahnkranz`): wird von oben auf den Knopf gesteckt. Innen hat sie 16 Nuten, in die die Rippen des Knopfs greifen, so dreht der Knopf mit, ohne zu rutschen. Außen sitzt ein Zahnkranz mit 34 Zähnen. Zwei kleine Madenschrauben sichern die Kappe zusätzlich.
- **Ritzel** (`motor_ritzel`): ein kleines Zahnrad mit 22 Zähnen auf der Motorwelle.
- **Motorhalter** (`motor_halter`): liegt wie ein Rahmen auf der Blende, ein Loch umschließt den Knopf und hält alles in Position. Der Motor hängt senkrecht davor. Zwei Stellschrauben drücken gegen die Vorderseite der Blende, damit der Halter waagerecht steht und nicht kippt.
- **Übersetzung:** 34 : 22, also etwa 1,55 : 1. Der Motor dreht etwas weiter als der Knopf, dafür hat er mehr Kraft am Knopf.
- **Kappe v0.4** (`motor_kappe_v04_koerper` + `motor_kappe_v04_zeichen`): gleiche Form, aber oben mit ✱, den Ziffern 1–7 und einem Strich je Stufe, weiß in die schwarze Kappe eingelegt (zweifarbiger Druck). Die Winkel sind vom Knopf abgemessen. Aufsetzen: Knopf von Hand auf eine Stufe drehen und die Kappe so aufstecken, dass diese Zahl vorne steht.
- **Von Hand bedienen:** Kappe nach oben abziehen (sie passt dabei noch unter den Querträger), oder bei ausgeschaltetem Motor einfach an der Kappe drehen. Mit dem optionalen [Winkelsensor](#7-der-winkelsensor-optional-handbedienung-erkennen) merkt die Firmware das.

Alle Maße wurden am echten Ofen gemessen. **Für einen anderen Ofen müssen die Teile angepasst werden** (z. B. in FreeCAD, Fusion oder Onshape über die STEP-Dateien).

### 2. Die Hauptplatine: das Gehirn (70 × 66 mm)

![Hauptplatine von oben](bilder/hauptplatine_oben.png)

| Bauteil | Was es tut |
|---|---|
| **ESP32-C3-WROOM-02** (U1) | kleiner Computer mit WLAN. Darauf läuft die Firmware mit Uhr, Wochenplan und Webseite. |
| **TMC2209** (U2) | Motortreiber. Er bekommt vom ESP32 nur „einen Schritt weiter“ und „Richtung“ und erzeugt daraus die Ströme für den Motor. Er arbeitet im SpreadCycle-Modus (mehr Kraft, leises Summen; auf das leisere StealthChop umschaltbar) und teilt jeden Motorschritt in 8 kleine Schritte. |
| **K7803** (U3) | Spannungswandler: macht aus 12 V die 3,3 V für die Elektronik. |
| **J1 „12V DC“** | Schraubklemme für das Netzteil (12 V, mindestens 1,5 A). |
| **J2 „USB“** | USB-C zum ersten Aufspielen der Firmware. **Dabei muss auch das 12-V-Netzteil angeschlossen sein.** |
| **J3 „MOTOR“** | Stecker (JST-XH, 4-polig) für den Schrittmotor. |
| **J6 „BEDIENTEIL“** | Netzwerkbuchse (RJ45) zum Bedienteil. |
| **J5 „DS18B20“** | optionaler Temperaturfühler am Ofen. |
| **J4 „ENDSTOP“** | Reserve für einen Endschalter, wird nicht gebraucht. |
| **J7 „AS5600“** | optionaler Winkelsensor (GND · 3V3 · SCL · SDA), ab Firmware 1.3.0 genutzt. |
| **SW1 RST, SW2 BOOT** | Neustart bzw. Flash-Modus (mit einer Büroklammer durch den Gehäusedeckel erreichbar). |
| **LED1 STAT, LED2 PWR** | Status und Betriebsspannung. |

Ab Firmware 1.1.1 stellt die Firmware den Motorstrom über die UART-Verbindung ein (in der Weboberfläche in mA, Standard 1100 mA, höchstens 1400 mA). Der Widerstand R9 (4,7 kΩ, etwa 0,7 A) gilt nur noch, wenn der Treiber nicht per UART antwortet. Löten ist für mehr Kraft also nicht nötig.

<details>
<summary>Pinbelegung des ESP32 (für Fortgeschrittene)</summary>

| ESP32-Pin | Funktion |
|---|---|
| IO0 | STEP (Schritt) zum Motortreiber |
| IO1 | DIR (Richtung) |
| IO3 | ENN (Motortreiber ein/aus) |
| IO4 / IO21 | I2C SDA / SCL (Display und Sensor im Bedienteil) |
| IO2 / IO8 | Leitung PLUS / Leitung MINUS (mit „Tasten tauschen“, ab Firmware 1.6.0, umgekehrt; nötig für Gehäuse v0.5) |
| IO5 | Endschalter (Reserve) |
| IO6 | DS18B20 |
| IO7 | Status-LED |
| IO10 / IO20 | UART zum TMC2209 |

</details>

### 3. Das Bedienteil: Display und Tasten am Ofen (48 × 62 mm)

<table>
  <tr>
    <td align="center" valign="top" width="50%"><img src="bilder/bedieneinheit.jpg" alt="Die fertige Bedieneinheit: schwarzes Gehäuse mit leuchtendem Display und den Tasten + und −"></td>
    <td align="center" valign="top" width="50%"><img src="bilder/bedienteil_oben.png" alt="Bedienplatine von oben"></td>
  </tr>
  <tr>
    <td align="center"><em>Die Bedieneinheit (gerendert aus dem 3D-Modell v0.3, außen 80,5 × 124 × 25 mm)</em></td>
    <td align="center"><em>Die Bedienplatine darin</em></td>
  </tr>
</table>

- **Zwei große Taster** (12 × 12 mm): oben PLUS, darunter MINUS.
- **SHT40**: misst Raumtemperatur und Luftfeuchte.
- **J2 „OLED“**: Anschluss für ein 2,42-Zoll-OLED-Display (128 × 64 Pixel, Controller SSD1309, I2C). Das Display wird separat gekauft.
- **J1**: Netzwerkbuchse zur Hauptplatine.

**Was das Display anzeigt:** Groß die aktuelle Stufe, rechts die Raumtemperatur, oben Uhrzeit und Luftfeuchte, unten der nächste Wechsel laut Wochenplan oder ein aktiver Boost bzw. Urlaub. Hält man beide Tasten gleichzeitig, öffnet sich ein kleines Menü.

![Alle Display-Ansichten](bilder/display_ansichten.png)

*Die Bilder zeigen den Stand vor Firmware 1.4.0 (mit Balken, ohne halbe Stufen und ohne Luftfeuchte). Die heutigen Ansichten stehen in der [Bedienungsanleitung für das Display](anleitung/display.md).*

Die Bilder sind aus der Display-Programmierung der Firmware nachgebildet, mit derselben Schrift und denselben Positionen. Das echte Display kann je nach Modell etwas anders wirken.

Das Gehäuse des Bedienteils wird an die **Gittertür vor dem Ofen** geklemmt: Eine Gegenplatte kommt hinter das Gitter, der Gitterhalter davor, zwei Schrauben ziehen beide zusammen. Danach schiebt man das Gehäuse von oben auf eine Schiene (Schwalbenschwanz) am Halter. Zum Abnehmen zieht man es einfach nach oben ab.
Der Halter ist für ein Gitter aus aneinanderliegenden Ringen gebaut (Ring-Abstand 33,2 mm). Bei einem anderen Gitter muss er angepasst werden.

### 4. Die Verbindung: ein normales Netzwerkkabel

Hauptplatine und Bedienteil sind mit einem **handelsüblichen Netzwerk-Patchkabel** verbunden. Es wird aber **kein Netzwerk** darüber betrieben, das Kabel trägt nur Strom, die Tastensignale und die Display-Daten. Wichtig:

- Das Kabel muss **1:1 belegt** sein (normales Patchkabel, **kein** Crossover-Kabel).
- Es sollte **kürzer als 3 m** sein.
- **Niemals** einen Router, Switch oder PC an diese Buchsen anschließen.

<details>
<summary>Belegung der RJ45-Buchse</summary>

1 SCL · 2 GND · 3 SDA · 4 3,3 V · 5 GND · 6 GND · 7 PLUS · 8 MINUS

</details>

### 5. Die Gehäuse und Druckteile

![Alle 12 Druckteile](bilder/druckteile.png)

Die Teile werden mit einem eigenen 3D-Drucker oder bei einem **3D-Druckdienst** gedruckt. Material: **ASA** (FDM-Druck). ASA hält Temperaturen bis etwa 90 °C aus; **PLA ist ungeeignet**, weil es in der Nähe des Ofens weich wird.

| Datei | Stück | Farbe | Baugruppe | Größe (mm) |
|---|---|---|---|---|
| `motor_kappe_zahnkranz.stl` | 1 | schwarz | Motoraufsatz | 54 × 54 × 16,5 |
| `motor_ritzel.stl` | 1 | schwarz | Motoraufsatz | 36 × 36 × 13,8 |
| `motor_halter.stl` | 1 | schwarz | Motoraufsatz | 66 × 89 × 24 |
| `schale.stl` (**v0.4**) | 1 | schwarz | Bedienteil | 80,5 × 124 × 25 |
| `rueckdeckel.stl` (**v0.4**) | 1 | schwarz | Bedienteil | 75 × 118,5 × 12 |
| `gitterhalter.stl` | 1 | schwarz | Bedienteil | 44 × 76 × 12,5 |
| `gitter_gegenplatte.stl` | 1 | schwarz | Bedienteil | 40 × 73 × 22 |
| `displayklammer.stl` | **2** | schwarz | Bedienteil | 10 × 10,5 × 1,5 |
| `taste_plus.stl` | 1 | weiß | Bedienteil | 15,5 × 15,5 × 10,9 |
| `taste_minus.stl` | 1 | weiß | Bedienteil | 15,5 × 15,5 × 10,9 |
| `hp_wanne.stl` | 1 | schwarz | Gehäuse Hauptplatine | 76 × 97 × 29 |
| `hp_deckel.stl` | 1 | schwarz | Gehäuse Hauptplatine | 76 × 72 × 22 |
| `display_testrahmen.stl` | 1 | beliebig | Testdruck (wird nicht eingebaut) | 80,5 × 60 × 10 |
| `motor_kappe_v04_koerper.stl` + `motor_kappe_v04_zeichen.stl` | 1 | schwarz + weiß | Motoraufsatz, ersetzt `motor_kappe_zahnkranz` | 54 × 54 × 16,5 |
| `motor_v04b_magnethuelse.stl` | 1 | schwarz | Winkelsensor (optional) | Ø 11 × 8 |
| `motor_v04b_sensorhalter.stl` | 1 | schwarz | Winkelsensor (optional) | 42 × 37 × 28 |

**Druckhinweise** (beim Druckdienst ins Notizfeld kopieren):

- Füllung (Infill) mindestens 40 %, Wände mindestens 3 Linien.
- `schale` und `display_testrahmen`: mit der **Front nach unten** auf die Druckplatte legen.
- `motor_kappe_zahnkranz` und `motor_ritzel`: flach liegend drucken (Zähne senkrecht zur Bauplatte), Füllung 60–100 %.
- Kappe v0.4: beide STL gleichzeitig laden und „als ein Objekt mit mehreren Teilen“ übernehmen, dem Teil „Zeichen“ das weiße Filament geben. Lage wie die alte Kappe (Zahnkranz unten); der Farbwechsel betrifft nur die letzten 3 Lagen.
- `motor_v04b_magnethuelse`: stehend, Magnettasche oben, ohne Stützen. `motor_v04b_sensorhalter`: so drucken, wie er eingebaut wird (Fuß unten), mit Stützen nur auf der Druckplatte unter Arm und Platinenaufnahme.
- `displayklammer`: flach liegend, 100 % Füllung. Die zwei Klammern sind nur 10 × 10,5 × 1,5 mm groß und gehen in der Lieferung leicht verloren.
- Tipp: eine zweite Kappe als Ersatz mitbestellen. Die Rippen des Knopfs wurden nur aus Fotos ausgemessen; an einem anderen Ofen kann die Kappe strammer oder lockerer sitzen.

#### Testdruck: zuerst den Display-Testrahmen drucken

Wo das Glas auf der Display-Platine sitzt, ist bei diesen 2,42"-Modulen je nach Händler verschieden und nirgends veröffentlicht. Online findet man nur die Maße des Panels selbst (Glas 60,5 × 37 mm, sichtbarer Bereich 57,01 × 29,49 mm, aktive Fläche 55,01 × 27,49 mm). Das Sichtfenster in v0.4 ist so groß wie der sichtbare Bereich und hat nach oben und unten je etwa 1 mm Reserve.

Bevor die ganze Schale gedruckt wird (mehrere Stunden), deshalb erst **`display_testrahmen.stl`** drucken (etwa 30 Minuten). Er enthält nur den Displaybereich der Schale: Front mit Sichtfenster, die zwei Haken oben, die Anlageleisten und die zwei Klammerdome.

1. Display oben unter die zwei Haken schieben, unten flach auflegen.
2. Von vorne prüfen: Ist **kein blauer Streifen** der Display-Platine zu sehen und bei eingeschaltetem Display das **ganze Bild** sichtbar, passt es. Dann die Schale drucken.
3. Passt es nicht: in [`3d-druck/cad/bedienteil_gehaeuse.py`](3d-druck/cad/bedienteil_gehaeuse.py) den Wert `WIN_DY` (Versatz des Fensters, in mm) anpassen und neu erzeugen, oder ein Foto von vorne machen und den Versatz daraus bestimmen.

#### Versionen des Bedienteil-Gehäuses

| Version | Datum | Änderung |
|---|---|---|
| v0.3 | 17.11.2026 | erste gedruckte Version |
| **v0.4** | 05.12.2026 | **Tasterlöcher korrigiert**: In v0.3 war der Bezugspunkt des Taster-Bauteils im Platinenlayout (Anschluss 1) als Tastermitte verwendet worden. Die echte Tastermitte liegt 6,25 mm weiter rechts und 2,5 mm tiefer, genau in der Platinenmitte. Die Platine sitzt jetzt mittig, die Taster mittig unter dem Display. **Sichtfenster** 3 mm tiefer und 29,5 statt 31 mm hoch. Platinendome und Schraublöcher im Rückdeckel bei x = ±20 mm, Schiene (Schwalbenschwanz) mittig. Gitterhalter, Gegenplatte, Tasten und Displayklammern sind in der Form unverändert. |
| v0.5 | 10.12.2026 | **Kleiner:** 76 × 90 × 28,4 mm. Platine um 180° gedreht, Display vor der RJ45-Buchse, Kabel oben heraus, nur noch 4 Schrauben. |
| **v0.5b** (in Betrieb) | 14.12.2026 | Nach dem Probedruck: **Sichtfenster 2 mm höher** (oben verdeckte der Rahmen 1–2 mm des Bildes, unten sah man den schwarzen Glasrand). Schiene und Anschlag am Rückdeckel bündig mit der Oberkante, damit er stehend gedruckt werden kann. Geändert sind `schale`, `rueckdeckel` und `probedruck_schale`. |

#### Gehäuse v0.5: kleiner, Platine gedreht

![Bedienteil-Gehäuse v0.5 am Gitter, im Schnitt und als Probedruck](bilder/bedienteil_v05.png)

Das Gehäuse v0.4 ist 124 mm hoch, weil Display und Bedienplatine übereinander sitzen. In v0.5 ist die Bedienplatine um 180° gedreht: Die Tasten sind unten, die RJ45-Buchse oben mit der Öffnung nach oben. Das Display sitzt vor dem oberen Teil der Platine und vor der Buchse. So wird das Gehäuse 34 mm niedriger und 4,5 mm schmaler, dafür 3,3 mm dicker.

- **Netzwerkkabel:** Der Stecker liegt im Gehäuse hinter dem Display. Er wird durch eine Öffnung in der Oberseite (15 × 17,8 mm) eingesteckt, das Kabel kommt oben heraus.
- **Display:** Haken und Klammern sind gleich wie in v0.4, das Fenster sitzt seit v0.5b 2 mm höher (das Bild oben zeigt noch die alte Lage). Statt der Führungsleisten führen die Seitenwände das Display. Die vier Litzen vom Display zu J2 müssen neu und länger sein (ca. 8 cm), weil J2 jetzt rechts sitzt.
- **Tasten:** Die obere Taste ist jetzt die bisherige MINUS-Taste. Die Kappen bleiben (+ oben, − unten), in der Weboberfläche muss deshalb **„Tasten tauschen“** an sein (ab Firmware 1.6.0, Standard an; Einstellungen → Bedienteil). Der Kragen der Kappen ist 14 statt 15,5 mm groß.
- **Nur 4 Schrauben**, alle durch die Platine: unten 2× M3 × 14 in die Dome, oben 2× M3 × 12 mit Mutter M3 vorne auf der Platine. Dazu 2× M3 × 6 für die Displayklammern. Gewindeeinsätze: 2 Platinendome, 2 Klammerdome.
- **Gitterhalter und Gegenplatte** bleiben wie bisher.

| Datei in `3d-druck/stl/bedienteil_v05/` | Stück | Farbe | Größe (mm) |
|---|---|---|---|
| `probedruck_schale.stl` | 1 | beliebig, PLA/PETG reicht | 76 × 90 × 28,4 |
| `schale.stl` | 1 | schwarz, ASA | 76 × 90 × 28,4 |
| `rueckdeckel.stl` | 1 | schwarz, ASA | 70,3 × 84,1 × 12 |
| `taste_plus.stl`, `taste_minus.stl` | je 1 | weiß | 14 × 14 × 14,2 |
| `displayklammer.stl` | 2 | schwarz | 10 × 10,5 × 1,5 |
| `kabelabdeckung_v02.stl` (optional) | 1 | schwarz | 19 × 14 × 23,3 |

**Drucken ohne Stützen:** die Schale mit der Front nach unten, den Rückdeckel stehend mit dem Anschlag unten (mit Brim), die Tasten mit der Kappe nach unten.

**Kabelabdeckung (optional, noch nicht gedruckt):** Der Keil verdeckt das Flachkabel, das oben aus der Steckeröffnung kommt. Er ist hinten offen, wird von oben eingesteckt und lässt sich bei eingestecktem Kabel abnehmen. Druck mit der offenen Rückseite auf der Platte, Brim empfohlen.

**Kabelhalter (optional, noch nicht gedruckt):** In [`3d-druck/stl/kabelhalter/`](3d-druck/stl/kabelhalter) liegen acht Varianten für Netzwerk-Flachkabel und Motorkabel: A bis D zum Kleben oder Schrauben, E bis H mit Kabelbinder an einem Stab. Die Kabelmaße (5,6 × 1,5 mm und Ø 6 mm) sind angenommen, vor dem Druck nachmessen.

**Probedruck:** Die `probedruck_schale` ist dieselbe Schale, aber die Seitenwände und der Boden sind offen, und es gibt keinen Rückdeckel. Zum Test die Platine mit 2× M3 × 8 von hinten in die unteren Dome schrauben. Damit prüfen:

1. Display unter die Haken schieben und die Klammern anschrauben. Liegt das leuchtende Bild mittig im Fenster?
2. Gehen beide Tasten sauber, ohne zu streifen?
3. Liegt das Display frei vor der RJ45-Buchse?
4. Patchkabel von oben einstecken: Rastet es ein, und kommt man an die Rastnase?
5. Passt J2 mit den angelöteten Litzen unter das Display?

**Annahmen, die der Probedruck prüfen soll:** RJ45-Buchse 12,7 mm hoch (Datenblatt); Stecker mit Tülle passt in die 23 mm über der Buchse; J2 mit Litzen höchstens 12 mm hoch; Lage des Bildbereichs (nach dem Probedruck korrigiert, noch zu bestätigen); der Kragen von 14 mm hält die Tastenkappe; die Mutter M3 hat an den oberen Platinenlöchern Platz.

Die Symbole + und − sind 0,8 mm tief in die weißen Tasten eingraviert und können mit Acryllack oder einem Lackstift schwarz ausgelegt werden.

Bei den Konstruktionen wurde per Computer geprüft, dass sich keine Teile überschneiden, auch nicht beim Drehen der Kappe über 360° und beim Aufschieben des Bedienteils. Die Toleranzen sind für FDM-Druck ausgelegt.

### 6. Die Firmware: die Software auf dem ESP32

Die Firmware ist mit **[ESPHome](https://esphome.io)** gebaut. ESPHome ist ein kostenloses Werkzeug: Man beschreibt in einer YAML-Datei, was der Chip tun soll, und ESPHome macht daraus ein fertiges Programm und spielt es auf.

Die Firmware besteht aus drei Dateien, die im selben Ordner liegen müssen:

- `heizung.yaml`: die Hauptdatei (Pins, Motor, Sensoren, Display, Menü, Webseite)
- `heizung_logik.h`: Wochenplan-Berechnung, Motorstrom, Stufenpositionen, die Rechnungen für den Winkelsensor, den Verlauf und das Funk-Thermometer
- `heizung_ui.js`: die eigene Weboberfläche

**Was sie kann:**

- **Stufen 1 bis 7.** ✱ (nur Zündflamme) fährt die Firmware ab Version 1.1.1 nicht mehr an.
- **Halbe Stufen (ab 1.4.0):** Neben 1 bis 7 auch 1½ bis 6½. Am Display steht das ½ als kleiner Bruch neben der Stufe, im Browser gibt es einen Regler in halben Schritten mit − und +. Die Tasten am Bedienteil schalten je eine halbe Stufe. Eine halbe Stufe ist die halbe „Schritte je Stufe“.
- **Wochenplan:** pro Wochentag bis zu 6 Wechsel, eingetragen als Text, z. B. `06:00=5 08:30=2 17:00=5.5 22:30=1` (Uhrzeit = Stufe, halbe Stufen mit Punkt).
- **„Manuell“ im Wochenplan (ab 1.10.0):** Ein Wechsel kann statt einer Stufe „Manuell“ sein (`17:00=M`, im Tagesplan die Taste „M“). Ab dieser Zeit verstellt der Plan nichts: Die Stufe bleibt, wie sie ist, eine Stufe von Hand gilt bis zum nächsten Wechsel mit Stufe. Ein ganzer Tag „Manuell“ geht mit `00:00=M`.
- **Planvorlagen (ab 1.12.0, nur im Browser):** Bis zu 5 ganze Wochenpläne lassen sich mit Namen im Gerät speichern, z. B. „Normal“ und „Ferien“. In der Karte „Wochenplan“ legt **Speichern als …** den jetzigen Plan ab, **Laden …** holt eine Vorlage zurück (dort auch umbenennen und löschen). Geladen wird die ganze Woche auf einmal. Ändert man danach den Plan, steht dort „(geändert)“; die Vorlage selbst ändert sich erst beim Überschreiben. Die Vorlagen sind auf jedem Gerät sichtbar, überstehen Neustart und Update und sind in der Sicherung enthalten.
- **Modus Wochenplan / Manuell (ab 1.8.0):** Im Modus **Wochenplan** gilt eine Stufe, die man im Browser wählt, bis zum nächsten Eintrag im Plan. Drückt man + oder − am Bedienteil, schaltet die Firmware ab 1.11.0 selbst auf **Manuell** um. Im Modus **Manuell** bleibt die gewählte Stufe, der Wochenplan verstellt nichts (auch nicht nach einem Urlaub). Umschalten am Bedienteil (Menü → „Modus“) oder im Browser (Karte „Modus“ über der Stufe).
- **Boost:** für eine einstellbare Dauer auf eine einstellbare Stufe (im Browser auch „+30 Minuten“).
- **Urlaub:** eine eigene, meist niedrige Stufe für eine Anzahl Tage; ab einer einstellbaren Uhrzeit am Rückkehrtag wird wieder normal geheizt.
- **Menü am Bedienteil:** beide Tasten gleichzeitig halten. Es enthält Modus (Wochenplan / Manuell), Boost, Urlaub, Referenzfahrt und **Info**.
- **Info-Seiten am Display** (Menü → Info, mit + / − blättern, beide Tasten = zurück): Netzwerk (IP, WLAN, Signal), Firmware (Version, Build-Zeit, ESPHome-Version), System (Laufzeit, letzter Neustart, Motortreiber, letzte Referenzfahrt, Uhrzeit), Sensoren, Winkel (Winkelsensor) und ab 1.9.0 Funk (Funk-Thermometer).
- **Display schonen:** Nach jeder Bedienung ist das Display 60 Sekunden hell, dann gedimmt und nach weiteren 4 Minuten aus. Wer es dauernd ablesen möchte, schaltet unter Einstellungen → Anzeige „Gedimmt anlassen“ ein: Im eingestellten Zeitfenster (z. B. 07:00 bis 22:00) bleibt es dann gedimmt an, außerhalb geht es wie gewohnt aus. Die gedimmte Helligkeit ist einstellbar. Weil der Kontrast allein bei diesen Displays kaum sichtbar dimmt, verkürzt die Firmware ab 1.3.1 im gedimmten Zustand zusätzlich die Vorladezeit der Pixel („Vorladung gedimmt“, 1 bis 15, kleiner = dunkler, Standard 2). Flackert das Bild, den Wert erhöhen; 15 entspricht dem Verhalten bis 1.3.0. Ein OLED altert mit jeder Stunde, in der es leuchtet, und stehende Elemente wie die Trennlinien brennen mit der Zeit leicht ein. Gedimmt geht das deutlich langsamer. Ist das Display aus, weckt der erste Tastendruck es nur (die Stufe ändert sich nicht); ist es gedimmt an, wirkt schon der erste Druck.
- **Display im Urlaub und um Planwechsel (ab 1.5.0):** Im Urlaub bleibt das Display ohne Bedienung aus, auch im Zeitfenster von „Gedimmt anlassen“ (Schalter „Im Urlaub aus“, Standard an). Eine Taste weckt es wie immer. Läuft der Wochenplan, ist das Display vor und nach jedem Wechsel im Plan gedimmt an, standardmäßig 10 Minuten („Gedimmt an um Planwechsel“, 0 bis 60 Minuten, 0 = nie). Bei einem Wechsel um 06:00 also von 05:50 bis 06:10, auch wenn es sonst aus wäre. Beides unter **Einstellungen → Anzeige**.
- **Einstellungen sichern (ab 1.4.1):** Unter **Einstellungen → Einstellungen sichern** lassen sich Wochenplan und alle Einstellungen als Datei speichern und wieder laden. Beim Laden setzt die Seite nur die Werte, die abweichen, und fragt vorher nach. Vor jedem Firmware-Update über die Weboberfläche sichert sie automatisch (als Datei und im Browser). Fehlen nach dem Neustart Werte, bietet sie „Wiederherstellen“ an. Nicht gesichert werden die aktuelle Stufe, laufender Boost oder Urlaub, der Testmodus und die Kalibrierung des Winkelsensors (die macht die nächste Referenzfahrt).
- **Verlauf (ab 1.7.0):** Karte „Verlauf“ auf der Startseite mit den letzten 24 Stunden, 3, 7 oder 14 Tagen: Raumtemperatur (Stundenmittel), Stufe (jeder Wechsel minutengenau) und wie lange der Brenner lief. Antippen zeigt die Werte einer Stunde. Gespeichert wird im Gerät, höchstens einmal pro Stunde und bei jedem Stufenwechsel; Neustart und Update übersteht er. Braucht die Uhrzeit aus dem Internet.
- **Funk-Thermometer (ab 1.9.0, optional):** siehe [Abschnitt 8](#8-das-funk-thermometer-optional). Ohne Thermometer ändert sich nichts.
- **Versionsnummer:** steht in `heizung.yaml` unter `substitutions → version` und erscheint im Info-Menü und in der Weboberfläche unter Diagnose. Bei jeder Änderung hochzählen.
- **Weboberfläche** mit Login, aufgeteilt in Bedienung, Wochenplan, Einstellungen und Diagnose. Sie zeigt auch Raumtemperatur, Luftfeuchte (vom Funk-Thermometer oder vom Bedienteil) und (falls angeschlossen) die Ofentemperatur.
- **Anmeldung (ab 1.14.0):** Benutzer und Passwort der Weboberfläche lassen sich unter Einstellungen → Anmeldung ändern. Vergessen? Am Bedienteil beide Tasten drücken → „Login zurücksetzen“, dann gilt wieder das Passwort aus der Firmware.
- **Uhrzeit** kommt automatisch aus dem Internet (Zeitzone Europe/Zurich, in `heizung.yaml` änderbar).
- **Motor:** Der Knopf dreht sich Richtung 1 schwerer als Richtung 7. Deshalb fährt der Motor Richtung 1 langsamer („Tempo runter“, Standard 150 Schritte/s) als Richtung 7 („Tempo hoch“, 300 Schritte/s) und arbeitet im SpreadCycle-Modus (mehr Kraft, leises Summen; abschaltbar). Strom und Tempo stehen unter **Einstellungen → Motor**.
- **Referenzfahrt:** Ohne Endschalter fährt der Motor gegen den festen Anschlag 7, weiter als der ganze Drehbereich, und rutscht dort durch (kurzes Rattern, gewollt). Danach kennt er die Position. Sie läuft beim Start, auf Wunsch täglich zu einer festen Uhrzeit und über das Menü. Der Ofen steht dabei für einige Sekunden auf 7. Mit Winkelsensor hält sie am Anschlag sofort an, und nach dem ersten Mal entfallen die Referenzfahrt beim Start und die tägliche Referenzfahrt.
- **Winkelsensor (ab 1.3.0, optional):** siehe [Abschnitt 7](#7-der-winkelsensor-optional-handbedienung-erkennen). Ohne Sensor ändert sich nichts.
- **Testmodus:** den Motor ohne Aufsatz von Hand fahren (Grad-Tasten, Position in %, Stopp, Nullpunkt), siehe [Motortest ohne Aufsatz](#schritt-6-firmware-aufspielen).
- **Update über den Browser:** neue Firmware als OTA-Datei direkt in der Weboberfläche hochladen, ohne USB-Kabel und ohne dass ESPHome im selben Netz laufen muss.
- **Diagnose im Web:** Firmware-Version mit Build-Zeit, ESPHome-Version, Grund des letzten Neustarts, Motortreiber (UART), Motorposition, WLAN, Laufzeit und – mit Winkelsensor – Sensorstatus, Stellung laut Sensor und Zähler für Handbedienung und Nachfahren.

**Alle Versionen** mit Änderungen und Hinweisen zum Update stehen in [`firmware/VERSIONEN.md`](firmware/VERSIONEN.md).

**So sieht die Weboberfläche aus:** Man öffnet sie im Browser auf dem Handy oder PC (`http://heizung.local`). Auf der Startseite stellt man die Stufe ein und sieht dieselbe Anzeige wie am Display. Darunter folgen Boost, Urlaub und der Wochenplan. Tippt man auf einen Tag, kann man dessen Wechsel bearbeiten und auf andere Tage übernehmen.

![Screenshots der Weboberfläche](bilder/weboberflaeche.jpg)

*Stand vor Firmware 1.4.0. Die heutigen Ansichten stehen in der [Bedienungsanleitung für den Browser](anleitung/webseite.md).*

Die Screenshots sind mit der echten Weboberfläche aus `firmware/heizung_ui.js` aufgenommen, aber mit simulierten Gerätedaten (entstanden, bevor die Hardware lief). Ist das Handy auf helles Design eingestellt, erscheint die Oberfläche hell.

### 7. Der Winkelsensor (optional): Handbedienung erkennen

Ein Schrittmotor meldet nicht zurück, wo er steht. Dreht man den Knopf von Hand, merkt die Firmware das ohne Sensor nicht und fährt beim nächsten Wechsel von der falschen Stelle aus. Der **AS5600** misst magnetisch den Winkel der Motorwelle: Ein kleiner, quer magnetisierter Magnet (Ø 6 × 2,5 mm) sitzt in einer Hülse auf dem oberen Wellenende, das Sensormodul (23 × 23 mm) 1,5 mm darüber auf einem Halter, der unter den zwei vorderen Motorschrauben mitgeklemmt wird. Die Kappe bleibt frei zugänglich.

Weil der Motor von ✱ bis 7 etwa 1,27 Umdrehungen macht, der Sensor aber nur 0–360° kennt, zählt die Firmware die Umdrehungen mit.

| Was | Wie |
|---|---|
| **Kalibrieren** | einmal eine Referenzfahrt: Die Firmware lernt, wie herum der Sensor dreht, und speichert den Anschlag 7. Sie hält dabei an, sobald die Welle stillsteht. |
| **Start** | Die Stellung kommt aus dem Sensor und der zuletzt gespeicherten Position, keine Referenzfahrt. Passt etwas nicht zusammen, fährt sie zur Sicherheit doch eine. |
| **Von Hand gedreht** | Steht der Knopf nach dem Drehen 1,5 s ruhig, übernimmt die Firmware die nächstliegende Stufe wie einen Tastendruck (gilt bis zum nächsten Eintrag im Plan). Der Motor fährt nicht nach. |
| **Angekommen?** | Nach jeder Fahrt vergleicht sie Motor und Sensor. Hat der Motor Schritte verloren, fährt sie bis zu zweimal langsamer nach, sonst meldet sie „Motor blockiert?“. |
| **Einstellungen** | Web → Einstellungen → Winkelsensor: ein/aus, Hand-Erkennung mit Schwelle (Standard 4° am Knopf), Nachfahren ein/aus, Diagnosewerte. |

Ohne angeschlossenen Sensor sieht die Firmware nur alle 5 s kurz am I2C-Bus nach und arbeitet sonst genau wie vorher. Grenze: Dreht man den Knopf bei **abgezogener** Kappe oder steckt die Kappe anders auf, stimmt die Kalibrierung nicht mehr – dann eine Referenzfahrt starten.

### 8. Das Funk-Thermometer (optional)

Der Fühler SHT40 sitzt im Bedienteil am Gitter direkt vor dem Ofen und misst dort eher die Wärme des Ofens als die des Raums. Ab Firmware 1.9.0 kann ein **ThermoPro TP357S** (auch andere Modelle TP35x/TP3xx) die Raumtemperatur liefern. Es sendet Temperatur, Luftfeuchte und Batteriestand alle paar Sekunden per Bluetooth LE. Der ESP32-C3 auf der Hauptplatine hat Bluetooth eingebaut und hört nur mit: kein Koppeln, keine zusätzliche Hardware, die ThermoPro-App funktioniert weiter.

| Was | Wie |
|---|---|
| **Einschalten** | ab Firmware 1.10.1 ist das Funk-Thermometer ab Werk aus, Bluetooth ist dann ganz abgeschaltet. Unter **Einstellungen → Funk-Thermometer** den Schalter „Funk-Thermometer benutzen“ einschalten. |
| **Einrichten** | danach nichts weiter zu tun: Ist keine MAC eingetragen, hört die Firmware 15 s zu und übernimmt das stärkste ThermoPro TP3xx in der Nähe. Am Display erscheint „Funk-Thermometer gefunden“. Ein bestimmtes Gerät trägt man unter **Einstellungen → Funk-Thermometer** mit seiner MAC ein (z. B. aus der App nRF Connect); „Neu suchen“ leert das Feld. |
| **Welche Temperatur gilt?** | Solange in den letzten 10 Minuten ein Wert ankam, die des Thermometers – am Display, auf der Startseite und im Verlauf, ebenso die Luftfeuchte. Sonst wieder die des Bedienteils (mit „Temperatur-Korrektur Bedienteil“). |
| **Ausfall** | Kommt 10 Minuten lang nichts, steht oben rechts im Display „Thermometer?“ statt der Luftfeuchte und im Web „(Bedienteil, Funk-Thermometer ohne Signal)“. |
| **Info und Diagnose** | Info-Seite 6 „Funk“: Zustand, Gerät, Werte, Signal, Batterie und wann der letzte Wert kam. Dieselben Werte in den Einstellungen. |
| **Ausschalten** | Schalter „Funk-Thermometer“ aus: Bluetooth ist ganz abgeschaltet (ab 1.10.1; bei 1.9.0 und 1.10.0 stoppte nur die Suche), Temperatur vom Bedienteil wie bis 1.8.0. Der Zustand bleibt über Neustarts erhalten. |

Das Datenformat ist dasselbe wie in der ESPHome-Komponente `thermopro_ble`. Die Firmware dekodiert es selbst, damit sie das Thermometer ohne Neukompilieren findet. Der ESP32-C3 teilt seine Antenne zwischen WLAN und Bluetooth; wird die Weboberfläche spürbar träge, das Funk-Thermometer ausschalten.

---

## Nachbauen Schritt für Schritt

> Bitte vorher [Sicherheit](#sicherheit) und [Offene Punkte](#offene-punkte) lesen. Der Aufbau ist an einem Ofen erprobt; für andere Öfen gilt Schritt 1.

### Schritt 1: Prüfen, ob der eigene Ofen passt

Der Motoraufsatz ist für ein **SIT-710-Minisit-Ventil** mit genau diesem Knopf ausgemessen. Vergleiche vor dem Bestellen:

- Knopf-Ø über die Rippen etwa 35,7 mm, 16 Rippen, Knopfhöhe 19,4 mm über der Blende
- über der Blende mindestens 40,5 mm frei
- vor der Blende Platz für den hängenden Motor (etwa 50 mm nach unten)
- Drehweg ✱ → 7 etwa 295° mit festen Anschlägen

Passt etwas nicht, die STEP-Dateien in einem CAD-Programm anpassen.

### Schritt 2: Platinen bestellen (fertig bestückt, z. B. bei JLCPCB)

Für jede der beiden Platinen:

1. Auf der Seite des Platinenherstellers die Datei **`…_Gerber.zip`** hochladen. Größe und Lagenzahl (2 Lagen) werden automatisch erkannt. Die übrigen Standardeinstellungen passen.
2. **Bestückung** (bei JLCPCB „PCB Assembly“) einschalten, Seite **Top**.
3. Die **Stückliste** `…_BOM_JLCPCB.csv` und die **Positionsdatei** `…_CPL_JLCPCB.csv` hochladen.
4. In der Vorschau prüfen, ob alle Bauteile richtig sitzen und richtig herum gedreht sind.
5. **Achtung RJ45-Buchse:** Die Buchse 54602-908LF (J6 auf der Hauptplatine, J1 auf dem Bedienteil) war bei JLCPCB nicht verfügbar und wurde nicht bestückt. Dann die Buchse separat kaufen (z. B. bei Conrad, Mouser, Digikey) und selbst einlöten. Sie hat nur Durchsteck-Pins und ist leicht zu löten.

Hersteller fertigen meist eine Mindestmenge (oft 5 Platinen), bestücken lassen kann man auch weniger.

### Schritt 3: Druckteile bestellen

1. Zuerst den [Display-Testrahmen](#testdruck-zuerst-den-display-testrahmen-drucken) drucken und mit dem eigenen Display prüfen.
2. Dann die 12 STL-Dateien aus [`3d-druck/stl/`](3d-druck/stl) selbst drucken oder bei einem Druckdienst hochladen (z. B. Craftcloud, JLC3DP oder ein lokaler Anbieter).
3. Material **ASA**, Verfahren **FDM**, Farben und Stückzahlen wie in der [Tabelle oben](#5-die-gehäuse-und-druckteile). Die Displayklammer wird **2×** gebraucht.
4. Die Druckhinweise beachten bzw. ins Notizfeld kopieren.

### Schritt 4: Einkaufsliste für die übrigen Teile

| Teil | Menge | Hinweis |
|---|---|---|
| Schrittmotor NEMA17, 40 mm lang (z. B. 17HS4417L) | 1 | Welle Ø 5 mm |
| OLED-Display 2,42", I2C, SSD1309, 4 Anschlüsse | 1 | Platine ca. 70,3 × 48,2 mm |
| Netzteil 12 V, mindestens 1,5 A | 1 | mit offenen Kabelenden oder passendem Adapter für die Schraubklemme |
| Netzwerk-Patchkabel, 1:1, unter 3 m | 1 | kein Crossover |
| RJ45-Buchse 54602-908LF | 2 | nur falls nicht bestückt (siehe Schritt 2) |
| JST-XH-Stecker 4-polig mit Crimpkontakten | 1 | für das Motorkabel |
| Temperaturfühler DS18B20 mit Kabel + JST-XH 3-polig | 1 | optional |
| Winkelsensor-Modul AS5600 (weiß, 23 × 23 mm, mit Magnet Ø 6 × 2,5 diametral) + JST-XH 4-polig | 1 | optional; 4 Adern (z. B. aus einem Rest Patchkabel) an J7 |
| Funk-Thermometer ThermoPro TP357S (Bluetooth) | 1 | optional, ab Firmware 1.9.0; wird nicht angeschlossen, einfach in den Raum stellen |
| Gewindeeinsätze M3 × 5,7 (z. B. ruthex), Bohrung 4,0 mm | 19 | werden mit dem Lötkolben eingeschmolzen |
| Madenschrauben (Gewindestifte) M3 | 3 | 2 in der Kappe, 1 im Ritzel |
| Zylinderschrauben M3 (DIN 912) | siehe unten | |
| dünne Litzen | | für Display und Motor |

Schrauben M3 (DIN 912) – die Längen sind an den Druckteilen nachgemessen (Dezember 2026):

| Stelle | Schraube | Stück | Grenze / Hinweis |
|---|---|---|---|
| Displayklammern → Klammerdom | **M3 × 6** | 2 | höchstens 6 mm: hinter dem Einsatz ist die Front nur 0,6 mm dick, M3 × 8 drückt sie heraus (notfalls 2 Unterlegscheiben unterlegen) |
| Rückdeckel → Platinendome (durch Distanzhülse und Platine) | M3 × 12, **besser M3 × 14** | 4 | 12 mm greift 3,4 mm, 14 mm greift 5,4 mm in den Einsatz; höchstens 15 mm |
| Rückdeckel → Eckdome oben | **M3 × 8** | 2 | höchstens 9 mm |
| Gitterhalter → Gegenplatte | M3 × 16 | 2 | 6 mm Gewinde im Einsatz; bis M3 × 20 möglich |
| Motor → Halter | M3 × 8 | 4 | das Gewinde im Motor ist nur etwa 4,5 mm tief; mit Sensorhalter die zwei vorderen **M3 × 10** |
| Stellschrauben im Motorhalter | M3 × 10 oder 12 | 2 | drücken gegen die Blendenfront |
| Deckel des Hauptplatinen-Gehäuses | **nur M3 × 10** | 4 | M3 × 12 stößt unten durch den Boden der Wanne; Köpfe sitzen etwa 19 mm tief, langer Inbus 2,5 mm nötig |
| Gewindestifte in der Kappe | M3 × 6–8 | 2 | nur leicht anziehen |
| Gewindestift im Ritzel | M3 × 6–8 | 1 | fest auf die Abflachung der Motorwelle |

Statt der Displayklammern gehen notfalls auch große M3-Unterlegscheiben (Karosseriescheiben Ø 12 mm).

### Schritt 5: Zusammenbauen

Alle Schritte gibt es auch als Bilder: [Montageanleitung mit Bildern](#montageanleitung-mit-bildern).

**Vorbereiten**

- Alle 19 Gewindeeinsätze mit dem Lötkolben einschmelzen. Bei ruthex-Einsätzen etwa 10–15 °C über der Drucktemperatur des Materials, für ASA also etwa 250–270 °C (Angabe des Herstellers beachten).
  - Das **glatte, schmalere Ende** des Einsatzes zuerst ins Loch, die Riffelung bleibt oben.
  - Ohne Kraft senkrecht einsinken lassen, bis der Einsatz **bündig** ist, nicht tiefer. An den Klammerdomen des Bedienteils und in der Wanne der Hauptplatine sind dahinter nur 0,6 bzw. 0,8 mm Material.
  - Direkt danach kurz etwas Flaches, Kaltes auf den Einsatz drücken, damit er gerade und bündig sitzt. Die Lötspitze nicht verzinnen.
- Ggf. die RJ45-Buchsen einlöten.

**Bedienteil**

1. Am Display die Lötbrücke **D2 schließen** (ein Lötpunkt über beide Felder). Ohne sie antwortet das Display nicht richtig.
2. Vier Litzen direkt an die Lötpunkte an der linken kurzen Seite des Displays löten (GND, VCC, SCL, SDA) und an die gleichnamigen Stifte von **J2** auf der Bedienplatine.
   **Keinen Dupont-Stecker** auf J2 stecken: Er ist etwa 2,5 mm zu hoch für das Gehäuse.
   Werden die Litzen stattdessen an die Lötpunkte oben in der Mitte gelötet, müssen sie direkt nach hinten und dann nach unten gebogen werden. Laufen sie über die Oberkante des Displays, kommt es nicht ganz unter die Haken.
3. Display von innen in die Schale legen, Glas nach vorne zum Fenster. Die Oberkante (Seite ohne Flachkabel-Aussparung) schräg unter die zwei Haken oben schieben, bis sie an der Wand anstößt, dann die Unterkante flach auflegen. Unten je eine Displayklammer auf die zwei Dome legen, die längere Seite zeigt über das Display, und mit M3 × 6 leicht anziehen. **Die Befestigungslöcher in den Ecken des Displays werden nicht benutzt.**
4. Tasten von innen einsetzen (PLUS oben), Bedienplatine auf die vier Dome legen (RJ45-Buchse unten im Ausschnitt). Die Platine hat keine eigenen Schrauben: Sie wird von den vier langen Schrauben des Rückdeckels gehalten. Rückdeckel mit 4 × M3 × 14 (oder 12) und 2 × M3 × 8 aufschrauben.
5. Gegenplatte hinter das Gitter, Gitterhalter davor, mit 2 × M3 × 16 verschrauben. Gehäuse von oben auf die Schiene schieben.
   Das Kabel an der Scharnierseite der Tür mit etwas Schlaufe verlegen, damit die Tür noch aufgeht.

**Motoraufsatz**

1. Motor mit 4 × M3 × 8 von oben an den Halter schrauben, das Kabel zeigt dabei nicht zur Blende.
2. Ritzel auf die Motorwelle stecken: **dicke Nabe nach unten zum Motor, Zähne nach oben**. Die Abflachung der Welle und die Gewindebohrung zeigen nach vorne (weg von der Blende). 0,7–1 mm Luft zur Motorplatte lassen (z. B. eine Visitenkarte unterlegen) und den Gewindestift fest auf die flache Seite der Welle ziehen.
3. Halter von oben über den Knopf auf die Blende setzen. Die zwei Stellschrauben so weit eindrehen, dass der Halter waagerecht steht.
4. Kappe von oben auf den Knopf stecken und leicht drehen, bis Rippen und Zähne greifen. Die zwei Madenschrauben nur leicht anziehen.
5. Das dünne Kupferröhrchen des Thermostatfühlers (tritt rechts unter der Blende aus) dabei nicht knicken.

**Hauptplatine**

1. Motorlitzen in den JST-Stecker crimpen und an J3 stecken. Die Kabel laufen durch die Kerben im Wannenrand.
2. Platine in die Wanne legen, Deckel mit 4 × M3 × 10 aufschrauben (nicht länger als 10 mm).
3. Gehäuse mit Schrauben oder Kabelbindern an den drei Laschen befestigen, etwa 30–80 cm vom Knopf entfernt und nicht direkt über heißen Flächen.

### Montageanleitung mit Bildern

Die Bilder sind direkt aus den Druckdateien erzeugt. Farben: **gelb** = Gewindeeinsatz, **blau / lila** = Schraube, **rot** = Gewindestift, gestrichelter Pfeil = Richtung, in der das Teil eingesetzt wird. Alle Bilder zusammen zum Ausdrucken: [`montage/Montageanleitung_Heizungsknopf.pdf`](montage/Montageanleitung_Heizungsknopf.pdf).

**Bedienteil (Gehäuse v0.4; die Unterschiede bei v0.5 stehen [hier](#gehäuse-v05-kleiner-platine-gedreht))**

| | |
|---|---|
| ![8 Gewindeeinsätze in der Schale](montage/01_bedienteil_schale_einsaetze.png) | ![Display, Displayklammern und Tasten](montage/02_bedienteil_display_klammern_tasten.png) |
| **1** · 8 Gewindeeinsätze in der Schale (4 Platinendome, 2 Klammerdome, 2 Eckdome) | **2** · Display unter die Haken, Displayklammern mit M3 × 6, Tasten von innen |
| ![Rückdeckel mit 6 Schrauben](montage/03_bedienteil_rueckdeckel.png) | ![Gitterhalter und Gegenplatte](montage/04_bedienteil_gitterhalter.png) |
| **3** · Rückdeckel: 4 × M3 × 14 (oder 12) durch die Platine, 2 × M3 × 8 oben | **4** · Gitterhalter vor, Gegenplatte hinter dem Gitter, 2 Einsätze und 2 × M3 × 16 |

**Motoraufsatz**

| | |
|---|---|
| ![Motor an den Halter schrauben](montage/05_motoraufsatz_motor_an_halter.png) | ![Stellschrauben in den Beinen des Halters](montage/06_motoraufsatz_stellschrauben.png) |
| **5** · Motor von unten an die Platte, 4 × M3 × 8 von oben | **6** · 2 Einsätze und 2 Stellschrauben in den Beinen |
| ![Einsätze und Gewindestifte in Kappe und Ritzel](montage/07_motoraufsatz_kappe_ritzel.png) | ![Ritzel auf die Motorwelle](montage/08_motoraufsatz_ritzel_auf_welle.png) |
| **7** · Einsätze und Gewindestifte in Kappe und Ritzel | **8** · Ritzel auf die Motorwelle: Nabe unten, Abflachung nach vorne, 0,7–1 mm Luft |

**Gehäuse der Hauptplatine**

| | |
|---|---|
| ![4 Gewindeeinsätze in der Wanne](montage/09_hauptplatine_wanne_einsaetze.png) | ![Deckel mit 4 Schrauben](montage/10_hauptplatine_deckel.png) |
| **9** · 4 Gewindeeinsätze in die Dome der Wanne | **10** · Platine einlegen, Deckel mit 4 × M3 × 10 |

**Was sich von v0.3 zu v0.4 geändert hat**

![Tasterlöcher in v0.3 und v0.4](montage/11_bedienteil_v03_zu_v04_taster.png)

### Schritt 6: Firmware aufspielen

**Der einfache Weg: fertiges Image, ohne ESPHome**

1. Unter [Releases](https://github.com/phil-schneider/heizungsknopf/releases/latest) die Datei `….factory.bin` herunterladen.
2. Hauptplatine per **USB-C** mit dem PC verbinden, [web.esphome.io](https://web.esphome.io) in Chrome oder Edge öffnen, „Connect“ → „Install“ und die Datei wählen.
3. WLAN eintragen: direkt danach auf derselben Seite, oder mit dem Handy über das WLAN „Heizung Fallback“ (Passwort `heizung123`).
4. Platine mit **12 V** versorgen und `http://heizung.local` öffnen. Anmeldung: `admin` / `heizung123`. Danach weiter mit Punkt 5 unten.

Updates: die Datei `….ota.bin` im Browser unter **Einstellungen → Firmware-Update** hochladen. WLAN und Einstellungen sollen dabei erhalten bleiben.

> [!WARNING]
> Das Passwort im fertigen Image ist öffentlich bekannt. Bitte gleich nach dem ersten Start ändern: **Einstellungen → Anmeldung** (ab Firmware 1.14.0, die Startseite erinnert daran). Das Passwort für „Heizung Fallback“ bleibt `heizung123`, dieses WLAN gibt es nur, solange das Gerät sein eigentliches WLAN nicht findet.
> Wer schon selbst kompiliert hat, darf das fertige Image **nicht** einspielen: Das Gerät verliert sonst sein WLAN.

**Selbst kompilieren, mit eigenen Passwörtern**

1. ESPHome installieren, z. B. mit Python: `pip install esphome` (Anleitung: [esphome.io](https://esphome.io/guides/installing_esphome)).
2. Im Ordner `firmware/` die Datei `secrets.example.yaml` nach **`secrets.yaml`** kopieren und WLAN-Name, Passwörter und Web-Login eintragen.
   Diese Datei wird nie ins Repository hochgeladen.
3. Hauptplatine mit **12 V** versorgen und per **USB-C** mit dem PC verbinden.
4. Im Ordner `firmware/` ausführen: `esphome run heizung.yaml`
5. Danach im Browser `http://heizung.local` öffnen. Klappt das nicht, die IP-Adresse des Geräts „heizung“ in der Geräteliste des Routers nachsehen. Unter **Einstellungen → Mechanik** die Werte abgleichen. Alle Positionen zählen in Schritten ab dem Anschlag 7 Richtung 1 (etwa 6,9 Schritte pro Grad am Knopf). Startwerte: Position Stufe 7 30, Schritte je Stufe 211, Grenze Richtung 1 1500. Erst Stufe 7 wählen und „Position Stufe 7“ nachstellen, bis die 7 auf der Marke steht, dann Stufe 1 wählen und „Schritte je Stufe“ nachstellen. Bleibt der Motor Richtung 1 hängen (Rattern), unter **Einstellungen → Motor** „Strom Fahren“ erhöhen oder „Tempo runter“ senken.
6. Spätere Updates gehen über WLAN, ohne USB-Kabel: entweder mit `esphome run heizung.yaml` aus dem gleichen Netz, oder direkt im Browser in der Weboberfläche unter **Einstellungen → Firmware-Update**. Dort eine Datei im **OTA-Format** hochladen (im ESPHome Device Builder: „Install“ → „Manual download“ → „OTA format“, Datei `….ota.bin`). Das ist praktisch, wenn ESPHome nicht im selben Netz läuft wie die Heizung.
7. **Nur mit Winkelsensor:** Modul mit dem Chip nach unten in den Sensorhalter legen, die vier Litzen (VCC, GND, SDA, SCL) an J7 anschließen und eine Referenzfahrt starten. Unter **Einstellungen → Winkelsensor** muss danach „ok“ stehen. Meldet er „kein Magnet“, stimmt der Abstand zwischen Magnet und Chip nicht (soll etwa 1,5 mm sein).
8. **Nur mit Funk-Thermometer:** Batterie einlegen und das Thermometer in den Raum stellen, nicht direkt neben den Ofen. Unter **Einstellungen → Funk-Thermometer** den Schalter „Funk-Thermometer benutzen“ einschalten (ab Werk aus). Nach spätestens etwa 20 Sekunden meldet das Display „Funk-Thermometer gefunden“. Unter **Einstellungen → Funk-Thermometer** steht dann „ok“ mit Temperatur und Signal.

**Ohne Python, mit dem ESPHome Device Builder von Home Assistant:** Die drei Dateien aus `firmware/` nach `/config/esphome/` kopieren und die Zeilen aus `secrets.example.yaml` unter „Secrets“ an die bestehende Datei anhängen (die Namen beginnen mit `heizung_` und kollidieren nicht mit anderen Geräten). Beim Gerät „Install“ → „Manual download“ → **„Factory format“** wählen. Die `.bin`-Datei dann am PC mit Chrome oder Edge auf [web.esphome.io](https://web.esphome.io) per USB aufspielen („Connect“ → „Install“).

**Motortest ohne Aufsatz:** Unter **Einstellungen → Motortest** den Schalter **Testmodus** einschalten. Dann macht die Firmware keine Referenzfahrt, und Wochenplan und Stufen bewegen den Motor nicht. Die aktuelle Stellung gilt als Nullpunkt. Auf der Startseite erscheint eine Karte „Motortest“ mit −90°, −10°, +10° und +90° (Grad am Knopf; der Motor selbst dreht 1,55-mal so weit), einem Feld für die Position in Prozent von „Grenze Richtung 1“, „Stopp“ und „Nullpunkt hier“. Die Tasten PLUS und MINUS am Bedienteil fahren im Testmodus je 10°. Strom (in mA) und Tempo lassen sich einstellen. Im Testmodus gibt es keine Begrenzung auf den Drehbereich, deshalb nur ohne Aufsatz oder vorsichtig benutzen. Beim Ausschalten startet die normale Referenzfahrt. Auch für den Test braucht die Platine 12 V, über USB allein dreht der Motor nicht.

---

## Zugriff von unterwegs

Die Weboberfläche ist für das Heimnetz gemacht und läuft über `http`. **Bitte keinen Port im Router freigeben:** Dann wäre die Heizung für das ganze Internet erreichbar, und die Daten liefen unverschlüsselt.

Der empfohlene Weg ist ein **VPN** ins Heimnetz. Das Handy baut eine verschlüsselte Verbindung zum Router auf und ist dann so verbunden wie zu Hause. Viele Router können das selbst.

**Beispiel FRITZ!Box** (ab FRITZ!OS 7.50, mit WireGuard):

1. In der FRITZ!Box ein MyFRITZ!-Konto einrichten, damit sie von außen unter einem festen Namen erreichbar ist.
2. Auf dem Handy die App „WireGuard“ installieren.
3. In der FRITZ!Box unter **Internet → Freigaben → VPN (WireGuard)** eine Verbindung hinzufügen und den QR-Code mit der App scannen.
4. Unterwegs das VPN einschalten und die **IP-Adresse** des Geräts öffnen, z. B. `http://192.168.178.50`. Der Name `heizung.local` funktioniert über VPN meist nicht. Die Adresse steht am Display unter **Info → Netzwerk**. In der FRITZ!Box am besten einstellen, dass das Gerät immer dieselbe Adresse bekommt.

Die genaue Anleitung steht beim [Hersteller](https://fritz.com/VPN). Manche Internetanschlüsse lassen keine Verbindungen von außen zu, z. B. einige über Kabel, Glasfaser oder Mobilfunk. Dann hilft der Anbieter weiter.

---

## Sicherheit

- **Nichts am Gasventil verändern.** Der Aufsatz dreht ausschließlich den vorhandenen Knopf, so wie ein Mensch. Alle Sicherheitseinrichtungen des Ofens (Thermostat, Flammenüberwachung) bleiben unverändert.
- Der Motor dreht nur zwischen **1 und 7** (bei der Referenzfahrt bis an den Anschlag 7). Er kann den Ofen weder zünden noch ganz ausschalten.
- Im Stillstand ist der Motor stromlos. Der Knopf lässt sich jederzeit von Hand drehen, oder man zieht die Kappe ab.
- Das Bedienteil hängt am Gitter vor dem Ofen und wird warm. Deshalb **ASA statt PLA**.
- Kabel nicht über heiße Flächen führen und nicht einklemmen.
- Wer unsicher ist: den Ofen vorher von einer Fachperson prüfen lassen.
- Nachbau auf eigene Verantwortung.

---

## Offene Punkte

Die Hardware ist gebaut und in Betrieb, die Firmware 1.13.0 läuft am Ofen. Noch offen:

- **Montageanleitung für das Bedienteil-Gehäuse v0.5:** Die Montagebilder zeigen noch v0.4.
- **Genauer anfahren:** Kappe und Zahnräder haben etwas Spiel. Die Firmware soll jede Stufe immer aus derselben Richtung anfahren.
- **Winkelsensor einbauen und am Ofen testen:** Bisher ist die Logik nur am PC simuliert ([`firmware/test/`](firmware/test)).
- **Funk-Thermometer am Gerät testen:** Wird das TP357S gefunden, und bleibt das WLAN stabil?

---

## Ideen für Verbesserungen

Das Gerät läuft, aber für eine nächste Version gibt es Wünsche. Noch ist nichts davon umgesetzt, Mithilfe ist willkommen.

**Neues Bedienteil mit Touch-Display**

- **Alles in einem Gerät:** ein besseres Display mit Touch und eigenem ESP32. Die Sensoren sitzen mit im Gehäuse.
- **Mehr direkt am Ofen bedienen:** Tasten auf dem Bildschirm statt nur + und −, z. B. für Modus, Boost und Urlaub
- **Lichtsensor:** Die Helligkeit des Displays passt sich dem Raum an.
- **Radarsensor:** Das Display geht an, wenn jemand davorsteht. Ein Infrarot-Melder könnte durch die Wärme des Ofens falsch auslösen.
- **Kleineres Gehäuse**

**Neue Funktionen in der Firmware**

- **Wunschtemperatur statt Stufe:** Man stellt z. B. 21 °C ein, und das Gerät wählt die Stufe selbst. Den Messwert kann das Funk-Thermometer im Raum liefern.
- **Nachricht aufs Handy**, z. B. wenn der Motor blockiert oder das Funk-Thermometer ausfällt
- **Home Assistant als Option:** für alle, die es schon nutzen. Ohne soll es weiter genauso funktionieren.

---

## Begriffe kurz erklärt

| Begriff | Bedeutung |
|---|---|
| **Gerber-Dateien** (`…_Gerber.zip`) | Die „Druckvorlage“ einer Platine: Kupferbahnen, Lötstopplack, Beschriftung, Bohrlöcher. Das ist die Datei, die der Platinenhersteller braucht. |
| **BOM** (Bill of Materials) | Stückliste: welche Bauteile auf die Platine kommen. Die Spalte „LCSC Part #“ ist die Bestellnummer beim Bauteillager von JLCPCB. |
| **CPL** (Component Placement List) | Positionsdatei: wo genau und wie gedreht jedes Bauteil sitzt. Damit bestückt die Maschine die Platine. |
| **`.kicad_pcb`** | Das Platinenlayout im kostenlosen Programm [KiCad](https://www.kicad.org) (Version 7). Zum Ansehen oder Ändern. |
| **STL** | 3D-Modell als Dreiecksnetz. Das Standardformat für 3D-Druckdienste. |
| **STEP** | 3D-Modell mit exakten Flächen. Besser geeignet, um ein Teil in einem CAD-Programm zu ändern. |
| **FDM** | 3D-Druck, bei dem geschmolzener Kunststoff Schicht für Schicht aufgetragen wird. |
| **ASA** | wetter- und hitzebeständiger Kunststoff (bis etwa 90 °C), ähnlich wie ABS. |
| **ESP32-C3** | kleiner, günstiger Mikrocontroller mit WLAN. |
| **ESPHome** | kostenloses Werkzeug, um ESP32-Firmware aus einer YAML-Beschreibung zu erzeugen. |
| **Schrittmotor (NEMA17)** | Motor, der sich in genauen kleinen Schritten dreht (200 pro Umdrehung). NEMA17 ist die Baugröße (42 × 42 mm). |
| **Motortreiber (TMC2209)** | Chip, der den Schrittmotor mit Strom versorgt und die Schritte erzeugt. |
| **Mikroschritt** | Der Treiber teilt jeden Motorschritt in kleinere Teilschritte (hier 8). Das macht die Bewegung leiser und feiner. |
| **I2C** | einfache Zwei-Draht-Verbindung zwischen Chips, hier für Display und Temperatursensor. |
| **RJ45 / Patchkabel** | der übliche Stecker und das Kabel für Netzwerkanschlüsse. Hier nur als praktisches 8-adriges Kabel genutzt. |
| **Gewindeeinsatz** | kleine Messinghülse mit Innengewinde, die heiß in Kunststoff gedrückt wird, damit Schrauben dauerhaft halten. |
| **Ritzel / Zahnkranz** | kleines bzw. großes Zahnrad eines Zahnradpaars. |

---

## Lizenz

© 2026 Philipp Schneider

| Was | Lizenz | Kurz gesagt |
|---|---|---|
| Firmware (alles in [`firmware/`](firmware)) | [MIT](firmware/LICENSE) | frei nutzen, ändern und weitergeben, Urheberhinweis und Lizenztext beilegen |
| Alles andere: Platinen, Druckteile, Bilder und Anleitung | [CC BY-NC-SA 4.0](LICENSE) | nachbauen, ändern und weitergeben erlaubt: mit Namensnennung, nicht kommerziell, Änderungen unter derselben Lizenz |

Die Kurzfassung ersetzt nicht den Lizenztext. Alles wird ohne Gewähr bereitgestellt, siehe auch [Sicherheit](#sicherheit).
