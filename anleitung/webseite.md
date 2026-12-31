# Bedienung im Browser

[← Übersicht](README.md) · [Kurzanleitung](kurzanleitung.md) · [Bedienung am Display](display.md)

## Öffnen

1. Handy oder PC muss im selben WLAN sein wie das Gerät.
2. Im Browser `http://heizung.local` öffnen (mit `http`, nicht `https`).
3. Klappt das nicht, die IP-Adresse nehmen. Sie steht am Display unter **Menü → Info → Netzwerk**, z. B. `http://192.168.1.47`.
4. Mit Benutzer und Passwort anmelden.

**Tipp:** Im Browsermenü des Handys „Zum Startbildschirm hinzufügen“ wählen, dann öffnet sich die Seite wie eine App. Für den Zugriff von außerhalb siehe [Zugriff von unterwegs](../README.md#zugriff-von-unterwegs).

## Die Startseite

<img src="bilder/web_start.png" width="320" alt="Startseite mit Anzeige, Modus, Stufe, Boost und Urlaub">

Oben steht dieselbe Anzeige wie am Ofen ([Bedeutung der Zeilen](display.md#die-anzeige)).

### Modus

| Modus | Verhalten |
|---|---|
| **Wochenplan** | Das Gerät wechselt die Stufe zu den eingestellten Zeiten. Eine Stufe, die man hier im Browser wählt, gilt bis zum nächsten Wechsel. |
| **Manuell** | Die Stufe bleibt, bis jemand sie ändert. Der Wochenplan ruht, bleibt aber gespeichert. |

> [!NOTE]
> Die Tasten am Ofen verhalten sich anders als der Browser: **+** oder **−** am Ofen schaltet ab 1.11.0 immer auf **Manuell** um.

### Stufe

Mit **−** und **+** je eine halbe Stufe, oder den Regler ziehen. Die Stufe ändert sich beim Loslassen, der Motor braucht dafür einige Sekunden. Die Stufe ist keine Temperatur: Wie warm es wird, regelt der Thermostat des Ofens.

### Boost

**30 min**, **1 h** oder **2 h** antippen. Der Ofen heizt so lange auf der Boost-Stufe (ab Werk 7) und geht danach von selbst zurück. Solange er läuft, steht oben diese Karte:

<img src="bilder/web_boost.png" width="320" alt="Karte Boost läuft mit den Tasten plus 30 Minuten und Beenden">

Wer währenddessen eine andere Stufe wählt, beendet den Boost. Die Boost-Stufe ändert man unter **Einstellungen → Boost & Urlaub**.

### Urlaub

<img src="bilder/web_urlaub_dialog.png" width="320" alt="Urlaub planen: Kalender mit Rückkehrtag, Uhrzeit und Stufe">

1. **Urlaub planen …** antippen.
2. Den **Rückkehrtag** antippen (höchstens 60 Tage voraus).
3. **Heizen ab:** Uhrzeit am Rückkehrtag, ab der wieder normal geheizt wird. Am besten etwas vor der Ankunft.
4. **Stufe während Urlaub** wählen, dann **Urlaub starten**.

Der Urlaub beginnt sofort. Mit **Ändern** oder **Beenden** auf der Startseite lässt er sich jederzeit anpassen:

<img src="bilder/web_urlaub_aktiv.png" width="320" alt="Karte Urlaub aktiv mit den Tasten Ändern und Beenden">

> [!IMPORTANT]
> Stufe 1 ist eine niedrige Heizstufe, aber keine Garantie gegen Frost. Bei längerer Abwesenheit im Winter sollte jemand nachsehen, ob der Ofen noch brennt.

## Wochenplan

<img src="bilder/web_wochenplan.png" width="320" alt="Karte Wochenplan mit einem Balken je Wochentag">

Jeder Balken ist ein Tag, die Zahlen darin sind die Stufen. Der Strich zeigt die aktuelle Zeit. Eine Stufe gilt bis zum nächsten Wechsel, auch über Mitternacht hinaus.

### Einen Tag ändern

<img src="bilder/web_tag.png" width="320" alt="Tagesplan für Samstag mit vier Wechseln, einer davon Manuell">

1. Den Tag antippen.
2. Je Wechsel die Uhrzeit und mit **−** / **+** die Stufe einstellen. 🗑 löscht einen Wechsel, **+ Wechsel hinzufügen** ergänzt einen (höchstens 6 pro Tag).
3. Soll derselbe Plan für andere Tage gelten, sie unter **Übernehmen für** antippen. Deren bisheriger Plan wird ersetzt.
4. **Speichern**. Ohne Speichern (✕) bleibt alles, wie es war.

**Taste M = Manuell (ab 1.10.0):** Ab dieser Zeit verstellt der Plan nichts. Die Stufe bleibt, wie sie ist, und wer sie ändert, behält sie bis zum nächsten Wechsel mit Stufe. Das passt für Zeiten, die jede Woche anders sind. Im Balken ist der Abschnitt gestreift.

### Vorlagen: ganze Wochen speichern und laden (ab 1.12.0)

Bis zu 5 Wochenpläne lassen sich mit Namen ablegen, z. B. „Normal“ und „Ferien“.

| Speichern als … | Laden … |
|---|---|
| <img src="bilder/web_vorlage_speichern.png" width="300" alt="Dialog Plan speichern mit Namensfeld und vorhandenen Vorlagen"> | <img src="bilder/web_vorlagen.png" width="300" alt="Dialog Planvorlagen mit Vorschau der Wochen Normal und Ferien"> |

**So legt man „Normal“ und „Ferien“ an:**

1. Den jetzigen Plan mit **Speichern als …** als „Normal“ ablegen.
2. Die Tage für die Ferien anpassen und mit **Speichern als …** als „Ferien“ ablegen.
3. Vor den Ferien **Laden … → Ferien**, danach **Laden … → Normal**.

Gut zu wissen:

- Eine Vorlage bleibt aktiv, bis man eine andere lädt. Nach Datum wechselt das Gerät nicht von selbst.
- Steht neben dem Namen **(geändert)**, weicht der Plan von der Vorlage ab. Die Vorlage ändert sich erst mit **Speichern als … → Überschreiben**.
- Beim Laden wird der jetzige Plan ersetzt. Ist er in keiner Vorlage gespeichert, warnt die Seite vorher.

## Verlauf (ab 1.7.0)

<img src="bilder/web_verlauf.png" width="320" alt="Karte Verlauf: Raumtemperatur, Stufe und Brennerzeit der letzten 24 Stunden">

Zeigt die letzten 24 Stunden, 3, 7 oder 14 Tage: oben die Raumtemperatur, darunter die Stufe und ganz unten, wie lange der Brenner lief (nur mit Ofenfühler). Ins Diagramm tippen zeigt die Werte dieser Stunde. Der Verlauf füllt sich stündlich und übersteht Neustart und Update.

## Einstellungen

Ganz unten auf der Startseite. Zahlen und Zeiten werden gleich übernommen, einen Speichern-Knopf gibt es nicht. Im Alltag braucht man nur wenige davon:

### Anzeige

<img src="bilder/web_anzeige.png" width="320" alt="Einstellungen Anzeige mit Helligkeit, Zeitfenster und Verhalten im Urlaub">

| Einstellung | Wofür? |
|---|---|
| **Display-Helligkeit** | Helligkeit nach einem Tastendruck |
| **Helligkeit gedimmt**, **Vorladung gedimmt** | wie dunkel das gedimmte Display ist. Ist es zu dunkel oder flackert es, die Vorladung erhöhen. |
| **Gedimmt anlassen** mit **von** / **bis** | Display bleibt in dieser Zeit dauernd ablesbar |
| **Gedimmt an um Planwechsel** | Minuten vor und nach jedem Wechsel, 0 = nie |
| **Im Urlaub aus** | Display bleibt im Urlaub dunkel, eine Taste weckt es |
| **Temperatur-Korrektur Bedienteil** | zeigt das Bedienteil 2 °C zu viel an, hier −2 eintragen |
| **Brenner-Schwelle** | ab welcher Ofentemperatur der Brenner als „an“ zählt (nur mit Ofenfühler) |

### Funk-Thermometer (ab 1.9.0)

Der Fühler im Bedienteil sitzt nah am Ofen und misst eher zu warm. Ein ThermoPro TP357S an einem anderen Platz im Raum zeigt es genauer. **Funk-Thermometer benutzen** einschalten, das Gerät sucht es dann selbst. Mehr dazu im [README](../README.md#8-das-funk-thermometer-optional).

### Anmeldung ändern (ab 1.14.0)

<img src="bilder/web_login.png" width="320" alt="Dialog Anmeldung ändern mit Benutzer, neuem Passwort und Wiederholung">

**Einstellungen → Anmeldung → Ändern …** Das Passwort braucht mindestens 8 Zeichen, ohne Umlaute. Danach muss man sich neu anmelden. **Vergessen?** Am Bedienteil hilft [Login zurücksetzen](display.md#login-zurücksetzen-ab-1140).

### Sichern und Update

<img src="bilder/web_sichern.png" width="320" alt="Einstellungen sichern und Firmware-Update">

**Sichern** speichert Wochenplan, Vorlagen und Einstellungen als Datei. **Datei wählen …** lädt sie wieder und zeigt vorher, was sich ändert. Das Passwort ist nicht enthalten.

**Neue Firmware einspielen:**

1. **Einstellungen → Firmware-Update → Datei wählen …** und die Datei mit der Endung `.ota.bin` nehmen.
2. Bestätigen. Die Seite sichert zuerst die Einstellungen und lädt dann hoch.
3. Seite offen lassen und das Netzteil nicht ausstecken, bis das Gerät neu gestartet ist.
4. Fehlen danach Einstellungen, bietet die Seite **Wiederherstellen** an.

> [!WARNING]
> Wer die Firmware selbst kompiliert hat, darf das fertige Image von GitHub nicht einspielen: Das Gerät verliert sonst sein WLAN. Mehr dazu in [Schritt 6](../README.md#schritt-6-firmware-aufspielen).

Die Bereiche **Mechanik**, **Motor**, **Referenzfahrt**, **Winkelsensor** und **Motortest** sind für das Einrichten gedacht und im [README](../README.md#schritt-6-firmware-aufspielen) erklärt. Im Alltag dort nichts ändern.

## Wenn etwas nicht klappt

| Problem | Lösung |
|---|---|
| Seite öffnet sich nicht | Im selben WLAN? Mit der IP-Adresse statt `heizung.local` versuchen. Ist das WLAN-Zeichen am Display durchgestrichen, fehlt dem Gerät das WLAN. |
| „Verbindung wird aufgebaut …“ | Einige Sekunden warten, sonst die Seite neu laden. Nach einem Update dauert es etwas länger. |
| Der Wochenplan schaltet nicht | Steht der Modus auf **Manuell**, läuft ein **Urlaub** oder steht im Plan gerade **M**? |
| Der Knopf steht falsch | **Einstellungen → Referenzfahrt → Starten** |
| „Motor blockiert?“ und andere Meldungen | siehe [Meldungen am Display](display.md#meldungen) |
