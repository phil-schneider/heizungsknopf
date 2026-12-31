"""Simuliertes Heizungs-Gerät: ESPHome-REST + /events, für Tests der Weboberfläche.
Aufruf: python3 mock_geraet.py <pfad/heizung_ui.js> <port>
Test-Endpunkte: POST /_reset (Werkseinstellungen wie nach Datenverlust), GET /_log, GET /_state,
POST /_status (ab 1.10.0: JSON-Felder, die den Status überschreiben, z. B. {"pm": 1, "ns": 0})
"""
import json, sys, threading, time, urllib.parse
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

UI = sys.argv[1]
PORT = int(sys.argv[2])

PLAN_WT = "06:00=5 08:30=2 17:00=5 22:30=1"
PLAN_WE = "08:00=5 13:00=3 17:00=5 23:00=1"


def default_state():
    s = {}
    for w in ["Mo", "Di", "Mi", "Do", "Fr"]:
        s["text/Plan " + w] = PLAN_WT
    for w in ["Sa", "So"]:
        s["text/Plan " + w] = PLAN_WE
    nums = {"Stufe": 3, "Boost Dauer": 60, "Boost Stufe": 7, "Urlaub Stufe": 1, "Urlaub Tage": 0,
            "Position Stufe 7": 30, "Schritte je Stufe": 211, "Grenze Richtung 1": 1500, "Tempo hoch": 300,
            "Tempo runter": 150, "Strom Fahren": 1100, "Strom Referenz": 800, "Hand Schwelle": 4,
            "Test Position": 0, "Strom Test": 800, "Test Tempo": 300, "Temperatur Korrektur": 0,
            "Brenner Schwelle": 35, "Helligkeit": 60, "Helligkeit gedimmt": 1, "Vorladung gedimmt": 2,
            "Display um Wechsel": 10}                                   # ab 1.5.0
    for k, v in nums.items():
        s["number/" + k] = v
    for k, v in {"Urlaub Heizen ab": "12:00:00", "Referenz Uhrzeit": "03:30:00",
                 "Display an von": "07:00:00", "Display an bis": "22:00:00"}.items():
        s["time/" + k] = v
    for k, v in {"Zeitplan": True, "Boost": False, "Referenz taeglich": True, "Winkelsensor": True,
                 "Hand erkennen": True, "Schrittverlust korrigieren": True, "Display gedimmt an": False,
                 "Display aus im Urlaub": True,                         # ab 1.5.0
                 "Tasten tauschen": True,                               # ab 1.6.0
                 "Funk-Thermometer": False,                             # ab 1.9.0, ab 1.10.1 ab Werk aus
                 "Testmodus": False, "Richtung umkehren": False, "SpreadCycle": True}.items():
        s["switch/" + k] = v
    s["number/Vorlage aktiv"] = 0                                       # ab 1.12.0: Planvorlagen
    for i in range(1, 6):
        s["text/Vorlage %d" % i] = ""
    s["sensor/Raumtemperatur"] = 21.4
    s["text/Funk MAC"] = ""                                             # ab 1.9.0: leer = sucht
    s["text_sensor/Funk Zustand"] = "sucht …"
    s["sensor/Temperatur Bedienteil"] = 24.6
    s["sensor/Luftfeuchte"] = 42                                         # ab 1.13.0 in der Display-Nachbildung
    s["text_sensor/Firmware"] = "1.9.0 (20.12.2026 23:00)"
    # ab 1.7.0: Verlauf (Format siehe hz::vl_text); zwei Stunden mit 20,5 / 21,0 °C, ein Wechsel auf Stufe 3
    h = int(time.time()) // 3600 - 2
    s["text_sensor/Verlauf"] = "V2;%d;GVeGao;AAAG" % h
    return s


STATE = default_state()
LOG = []
CLIENTS = []
LOCK = threading.Lock()
DOWN_UNTIL = 0.0


def ev(id_, v):
    d = {"id": id_, "name": id_.split("/", 1)[1]}
    dom = id_.split("/")[0]
    if dom == "number":
        d["value"] = ("%g" % v)
        d["state"] = d["value"]
    elif dom == "switch":
        d["value"] = v
        d["state"] = "ON" if v else "OFF"
    else:
        d["value"] = v
        d["state"] = v
    return d


def funk_zustand():          # ab 1.9.0: 0 aus, 1 sucht, 2 ok (3 = kein Signal über /_funk)
    if not STATE["switch/Funk-Thermometer"]:
        return 0
    if not STATE["text/Funk MAC"]:
        return 1
    return FUNK_WEG[0] and 3 or 2


FUNK_WEG = [False]
STATUS_EXTRA = {}            # ab 1.10.0: über POST /_status gesetzte Felder


def status_json():
    return json.dumps({"fk": funk_zustand(), "s": STATE["number/Stufe"], "b": STATE["number/Stufe"], "zp": 1 if STATE["switch/Zeitplan"] else 0,
                       "ov": 0, "be": 0, "ue": 0, "t": int(time.time()), "h": 1, "hl": 0, "hf": 0, "tu": 1, "tm": 0,
                       "nd": "", "nt": "17:00" if STATE["switch/Zeitplan"] else "", "ns": 5 if STATE["switch/Zeitplan"] else -1, "as": 0, "ak": 0, "hd": 0, "bl": 0, "pm": 0, **STATUS_EXTRA})


B64 = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"


def vorlage_laden(nr):       # ab 1.12.0, wie Skript vorlage_laden / hz::vorlage_lesen
    txt = STATE.get("text/Vorlage %d" % nr, "")
    if "|" not in txt:
        return
    for w, t in zip(["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"], txt.split("|", 1)[1].split(".")):
        aus = []
        for i in range(0, len(t), 3):
            x = 0
            for c in t[i:i + 3]:
                x = x * 64 + B64.index(c)
            m, hs = x >> 4, x & 15
            aus.append("%02d:%02d=%s" % (m // 60, m % 60, "M" if hs == 0 else "%g" % (hs / 2)))
        k, neu = "text/Plan " + w, " ".join(aus)
        if STATE[k] != neu:
            STATE[k] = neu
            push(ev(k, neu))


def push(d):
    data = ("event: state\ndata: " + json.dumps(d) + "\n\n").encode()
    with LOCK:
        for c in list(CLIENTS):
            try:
                c.wfile.write(data); c.wfile.flush()
            except Exception:
                CLIENTS.remove(c)


def reboot(reset):
    global DOWN_UNTIL, STATE
    DOWN_UNTIL = time.time() + 2.0
    with LOCK:
        for c in CLIENTS:
            try:
                c.close_connection = True
                c.connection.shutdown(2)
            except Exception:
                pass
        CLIENTS.clear()
    if reset:
        STATE = default_state()


class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def send(self, code, body, ctype="text/plain"):
        b = body.encode() if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        p = urllib.parse.urlparse(self.path)
        if time.time() < DOWN_UNTIL and p.path not in ("/_log", "/_state"):
            self.close_connection = True      # wie ein Gerät im Neustart: keine Antwort
            return
        if p.path == "/":
            return self.send(200, '<!DOCTYPE html><html><head><meta charset="utf-8"></head><body><esp-app></esp-app><script src="/0.js"></script></body></html>', "text/html")
        if p.path == "/0.js":
            return self.send(200, open(UI, "rb").read(), "application/javascript")
        if p.path == "/_log":
            return self.send(200, json.dumps(LOG), "application/json")
        if p.path == "/_state":
            return self.send(200, json.dumps(STATE), "application/json")
        if p.path == "/events":
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            self.wfile.write(b"retry: 1000\n\n")
            for k, v in STATE.items():
                self.wfile.write(("event: state\ndata: " + json.dumps(ev(k, v)) + "\n\n").encode())
            self.wfile.write(("event: state\ndata: " + json.dumps({"id": "text_sensor/Status", "value": status_json(), "state": status_json()}) + "\n\n").encode())
            self.wfile.flush()
            with LOCK:
                CLIENTS.append(self)
            try:
                while self in CLIENTS:
                    time.sleep(0.2)
            except Exception:
                pass
            return
        self.send(404, "not found")

    def do_POST(self):
        p = urllib.parse.urlparse(self.path)
        n = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(n) if n else b""
        if p.path == "/_funk_weg":                # Test: Funk-Thermometer ohne Signal
            FUNK_WEG[0] = True
            push({"id": "text_sensor/Status", "value": status_json(), "state": status_json()})
            return self.send(200, "ok")
        if p.path == "/_status":                  # Test (ab 1.10.0): Statusfelder überschreiben
            STATUS_EXTRA.clear()
            STATUS_EXTRA.update(json.loads(body or b"{}"))
            push({"id": "text_sensor/Status", "value": status_json(), "state": status_json()})
            return self.send(200, "ok")
        if p.path == "/_reset":
            reboot(True)
            return self.send(200, "ok")
        if p.path == "/update":
            LOG.append({"update": len(body)})
            self.send(200, "Update Successful!")
            threading.Timer(0.5, reboot, args=(True,)).start()   # simuliert: Einstellungen nach Update weg
            return
        if time.time() < DOWN_UNTIL:
            return self.send(503, "rebooting")
        parts = [urllib.parse.unquote(x) for x in p.path.strip("/").split("/")]
        if len(parts) != 3:
            return self.send(404, "bad")
        dom, name, meth = parts
        q = urllib.parse.parse_qs(p.query, keep_blank_values=True)
        val = q.get("value", [None])[0]
        id_ = dom + "/" + name
        if val is None and body and "urlencoded" in (self.headers.get("Content-Type") or ""):   # wie ESPHome: erst Body, dann Adresse
            val = urllib.parse.parse_qs(body.decode(), keep_blank_values=True).get("value", [None])[0]
        LOG.append({"id": id_, "m": meth, "v": val})
        if id_ == "text/Anmeldung":                # ab 1.14.0: nur schreiben, der Wert wird nie gesendet
            STATUS_EXTRA["lg"] = 1
            push({"id": "text_sensor/Status", "value": status_json(), "state": status_json()})
            return self.send(200, "")
        if dom == "button":
            return self.send(200, "")
        if id_ not in STATE:
            return self.send(404, "no entity")
        if dom == "number":
            STATE[id_] = float(val)
            if name == "Vorlage aktiv":
                vorlage_laden(int(float(val)))
        elif dom == "switch":
            STATE[id_] = meth == "turn_on"
        elif dom == "time":
            STATE[id_] = val if len(val) == 8 else val + ":00"
        elif dom == "text":
            STATE[id_] = val
        push(ev(id_, STATE[id_]))
        if id_ in ("switch/Zeitplan", "number/Stufe", "switch/Funk-Thermometer", "text/Funk MAC"):   # wie das Gerät
            push(ev("text_sensor/Status", status_json()))
        self.send(200, "")


ThreadingHTTPServer.daemon_threads = True
ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
