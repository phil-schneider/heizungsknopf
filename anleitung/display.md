# Bedienung am Display

[← Übersicht](README.md) · [Kurzanleitung](kurzanleitung.md) · [Bedienung im Browser](webseite.md)

<img src="../bilder/bedienteil_am_ofen.jpg" width="300" alt="Bedienteil am Ofengitter mit Display und den Tasten Plus und Minus">

## Die Anzeige

<img src="bilder/display_normal.png" width="420" alt="Display: Stufe 5, 20,9 Grad, 19:42 Uhr, 48 Prozent Luftfeuchte, nächster Wechsel 22:30 auf Stufe 1">

| Wo | Was |
|---|---|
| oben links | WLAN-Empfang, durchgestrichen = keine Verbindung |
| oben Mitte | Uhrzeit (kommt aus dem Internet) |
| oben rechts | Luftfeuchte (ab 1.13.0) |
| groß links | eingestellte Stufe, 1 bis 7 |
| groß rechts | Raumtemperatur |
| unten | was als Nächstes passiert |

Halbe Stufen stehen als Bruch neben der Zahl, hier 3½:

<img src="bilder/display_halbe_stufe.png" width="300" alt="Display mit Stufe dreieinhalb im manuellen Modus">

### Die unterste Zeile

| Anzeige | Bedeutung |
|---|---|
| `22:30 > Stufe 1` | Wochenplan: nächster Wechsel um 22:30 auf Stufe 1. Ist er erst an einem anderen Tag, steht der Tag davor (`Di 06:00`). |
| `22:30 > 1` und rechts `geändert` | Wochenplan: Die Stufe wurde im Browser verstellt und gilt bis 22:30. |
| `22:30 > 1` und rechts `von Hand` | Dasselbe, der Knopf wurde von Hand gedreht (nur mit Winkelsensor). |
| `22:30 > 1` und rechts `manuell` | Im Plan steht gerade „Manuell“: Bis 22:30 verstellt er nichts (ab 1.10.0). |
| `17:00 > Manuell` | Ab 17:00 verstellt der Plan nichts mehr (ab 1.10.0). |
| `Manueller Modus` | Die Stufe bleibt, bis jemand sie ändert. Der Wochenplan ruht. |
| `Boost bis 20:42` und rechts `> 5` | Boost läuft, danach gilt Stufe 5. |
| `Urlaub bis 18.01.` | Urlaubsstufe bis zum Rückkehrtag. |
| `kein Wechsel` | Der Wochenplan ist leer. |

| | Beispiele | |
|---|---|---|
| <img src="bilder/display_geaendert.png" width="260" alt="Stufe 4, 22:30 auf 1, geändert"> | <img src="bilder/display_boost.png" width="260" alt="Stufe 7, Boost bis 20:42, danach 5"> | <img src="bilder/display_urlaub.png" width="260" alt="Stufe 1, Urlaub bis 18.01."> |

## Die Tasten

| Taste | Wirkung |
|---|---|
| **+** | eine halbe Stufe wärmer |
| **−** | eine halbe Stufe kälter |
| **beide etwa 1 Sekunde halten** | Menü öffnen |

- **Der erste Druck weckt nur**, wenn das Display ganz dunkel ist. Leuchtet es schwach, wirkt schon der erste Druck.
- **Die Stufe ändert sich beim Loslassen.** Für mehrere halbe Stufen mehrmals drücken.
- **+ oder − schaltet auf Manuell (ab 1.11.0):** Läuft der Wochenplan, ruht er nach einem Tastendruck, und die neue Stufe bleibt. Zurück geht es über Menü → **Modus**. Bei älteren Versionen gilt die Stufe nur bis zum nächsten Wechsel im Plan.
- **Ein laufender Boost endet**, sobald man die Stufe verstellt.

<img src="bilder/display_hinweis_manuell.png" width="300" alt="Hinweis am Display: Manueller Modus, Stufe 5,5">

## Das Menü

Beide Tasten zusammen etwa 1 Sekunde halten.

| oben | weiter unten |
|---|---|
| <img src="bilder/display_menue.png" width="340" alt="Menü mit Modus, Boost 1 h, Urlaub, Referenzfahrt und Info"> | <img src="bilder/display_menue_unten.png" width="340" alt="Unterer Teil des Menüs mit Login zurücksetzen und Exit"> |

- **+** geht nach oben, **−** nach unten. Weiter unten kommen noch zwei Punkte.
- **Beide Tasten kurz zusammen drücken** wählt den markierten Punkt aus.
- Nach 20 Sekunden ohne Eingabe schließt das Menü von selbst.

| Punkt | Was passiert |
|---|---|
| **Modus** | wechselt zwischen **Wochenplan** und **Manuell** |
| **Boost 1 h** | heizt 1 Stunde auf der Boost-Stufe (ab Werk 7), danach geht es von selbst zurück. Läuft schon ein Boost, beendet ihn derselbe Punkt. |
| **Urlaub** | siehe unten |
| **Referenzfahrt** | Der Motor fährt an den Anschlag 7 und findet so seine Position wieder. Nützlich, wenn der Knopf nicht auf der angezeigten Stufe steht. |
| **Info** | Adresse, Version und Zustand des Geräts, siehe unten |
| **Login zurücksetzen** | wenn das Passwort der Webseite vergessen ist (ab 1.14.0), siehe unten |
| **Exit** | Menü schließen |

> [!NOTE]
> Bei der Referenzfahrt steht der Ofen einige Sekunden auf 7, und der Motor rattert kurz am Anschlag. Das ist gewollt. Ohne Winkelsensor läuft sie auch nach jedem Einschalten und auf Wunsch einmal täglich.

### Urlaub einstellen

<img src="bilder/display_urlaub_einstellen.png" width="300" alt="Urlaub einstellen: 7 Tage, bis Montag 18.01. 12:00">

1. Menü → **Urlaub**.
2. Mit **+** und **−** die Zahl der Tage wählen (bis 30, gedrückt halten zählt schneller). Unten steht, wann wieder geheizt wird.
3. **Beide Tasten** = OK.

**Früher zurück?** Noch einmal Menü → **Urlaub**, mit **−** auf 0 gehen, beide Tasten. Die Stufe während des Urlaubs und die Uhrzeit am Rückkehrtag stellt man im [Browser](webseite.md#urlaub) ein.

### Info

<img src="bilder/display_info.png" width="300" alt="Info-Seite 1, Netzwerk: IP-Adresse, Name, WLAN und Signal">

Mit **+** und **−** blättern, beide Tasten = zurück. Die Seiten schließen nach 60 Sekunden.

| Seite | Inhalt |
|---|---|
| 1 Netzwerk | IP-Adresse für den Browser, WLAN-Name, Signal |
| 2 Firmware | Version |
| 3 System | Laufzeit, letzter Neustart, letzte Referenzfahrt |
| 4 Sensoren | Ofentemperatur (falls der Fühler da ist), Luftfeuchte |
| 5 Winkel | Winkelsensor (optional) |
| 6 Funk | Funk-Thermometer mit Batteriestand (optional) |

### Login zurücksetzen (ab 1.14.0)

<img src="bilder/display_login.png" width="300" alt="Rückfrage Login zurücksetzen: Plus für Ja, Minus für Nein">

**+** = Ja, **−** = Nein. Danach startet das Gerät neu, und für die Webseite gelten wieder Benutzer und Passwort aus der Firmware. Wochenplan und Einstellungen bleiben.

## Meldungen

| Meldung | Was tun? |
|---|---|
| `Referenzfahrt…` | Kurz warten, der Motor sucht seine Position. |
| `Referenz?` | Die Referenzfahrt hat nicht geklappt. Prüfen, ob die Kappe richtig sitzt, dann Menü → **Referenzfahrt**. |
| `Motor blockiert?` | Der Knopf hat die Stufe nicht erreicht (nur mit Winkelsensor). Prüfen, ob etwas klemmt, dann eine andere Stufe wählen oder eine Referenzfahrt starten. |
| `Thermometer?` oben rechts | Seit 10 Minuten kein Signal vom Funk-Thermometer. Batterie prüfen oder das Thermometer näher stellen. Bis dahin misst der Fühler im Bedienteil. |
| `Warte auf Uhrzeit` oder `--:--` | Das Gerät hat noch keine Uhrzeit. WLAN und Internet prüfen. So lange laufen Wochenplan, Boost und Urlaub nicht. |
| `Treiber-UART?` | Der Motor bekommt nur schwachen Strom. Gerät kurz stromlos machen. Kommt die Meldung wieder, die Hauptplatine prüfen. |
| `TESTMODUS` | Der Motortest ist an, Wochenplan und Stufen bewegen den Motor nicht. Ausschalten im Browser: Einstellungen → Motortest. |

## Wann ist das Display an?

Nach jeder Bedienung ist es 1 Minute hell, dann 4 Minuten gedimmt und danach aus. Das schont das Display.

- **Rund um einen Wechsel im Wochenplan** ist es gedimmt an, ab Werk 10 Minuten davor und danach.
- **Im Urlaub** bleibt es aus, bis man eine Taste drückt.
- **Dauernd ablesbar:** im Browser „Gedimmt anlassen“ einschalten, siehe [Anzeige](webseite.md#anzeige).

## Den Knopf von Hand drehen

Der Motor ist im Stillstand stromlos, die Kappe lässt sich also drehen. **Ohne Winkelsensor merkt das Gerät davon nichts:** Beim nächsten Wechsel steht der Knopf dann falsch. Deshalb besser die Tasten benutzen oder danach eine Referenzfahrt starten. Mit Winkelsensor übernimmt das Gerät die nächstliegende Stufe von selbst.

**Ganz ohne Gerät heizen oder den Ofen abstellen:** Netzteil ausstecken und die Kappe nach oben abziehen. Dann dreht man den Knopf wie früher.

**Kappe wieder aufsetzen:** Den Knopf auf eine Stufe drehen, z. B. 3, und die Kappe so aufstecken, dass dieselbe Zahl vorne steht. Dann das Netzteil einstecken.
