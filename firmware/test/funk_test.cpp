// Test Funk-Thermometer ThermoPro TP357S (ab 1.9.0).
//  1. Dekodierung hz::tp_lesen mit echten Bytes (Beispiel einer TP357-Werbung „C2 CC 00 2A 22 0B 01“:
//     20,4 °C, 42 %, Batterie voll) und Grenzfällen, MAC-Text, Frische, Zustände.
//  2. Die Lambdas aus heizung.yaml unverändert (Empfang, Suche im Sekundentakt, Text „Funk MAC“,
//     Auswahl „Raumtemperatur“/„Luftfeuchte“) gegen eine Nachbildung der ESPHome-Schnittstelle
//     (ESPBTDevice wie in ESPHome 2026.12: get_name(), address_uint64(), get_rssi(),
//     get_manufacturer_datas() mit uuid.uuid16() und data).
// Aufruf im Ordner firmware/test:
//   python3 funk_extract.py && g++ -std=c++17 -Wall -o funk_test funk_test.cpp && ./funk_test
// Rückgabewert 0 = alle Prüfungen ok.
#include "../heizung_logik.h"
#include <cmath>
#include <cstdio>
#include <functional>
#include <string>
#include <vector>
using namespace std;
#define id(x) x
#define ESP_LOGI(tag, ...) (printf("     [%s] ", tag), printf(__VA_ARGS__), printf("\n"))
#define ESP_LOGW(tag, ...) (printf("     [%s] W ", tag), printf(__VA_ARGS__), printf("\n"))

static int fehler = 0, pruef = 0;
static void ok(bool b, const string &was) {
  pruef++;
  if (!b) fehler++;
  printf("%s %s\n", b ? "OK  " : "FEHL", was.c_str());
}
static bool nah(float a, float b) { return fabsf(a - b) < 0.01f; }

// ---------- Nachbildung der ESPHome-Teile ----------
static uint32_t MS = 0;
uint32_t millis() { return MS; }
struct UUID { uint16_t v; uint16_t uuid16() const { return v; } };
struct ServiceData { UUID uuid; vector<uint8_t> data; };
struct NameRef { const char *p; const char *c_str() const { return p; } };
struct Geraet {
  uint64_t adr; int rssi; string name; vector<ServiceData> md;
  uint64_t address_uint64() const { return adr; }
  int get_rssi() const { return rssi; }
  NameRef get_name() const { return NameRef{name.c_str()}; }
  const vector<ServiceData> &get_manufacturer_datas() const { return md; }
};
struct Sw { bool state; } funk_sw{true};
struct SensorW { float state = NAN; bool hs = false; bool has_state() const { return hs; } };
SensorW temp_bt, feuchte_bt;
struct Tpl { function<float()> f; float state = NAN; void update() { state = f(); } };
struct Script { int n = 0; void execute() { n++; } } status_senden;
struct Hinweis { string a, b; void execute(const string &x, const string &y) { a = x; b = y; } } zeige_hinweis;

uint32_t funk_ms = 0, funk_such_t0 = 0;
float funk_temp = NAN, funk_feuchte = NAN;
int funk_akku = -1, funk_rssi = 0, funk_such_rssi = -999;
uint64_t funk_such_mac = 0;

struct Text;
void funk_mac_wert(const string &x);
struct Text {
  string state;
  struct Call {
    Text *t; string v;
    void set_value(const string &s) { v = s; }
    void perform() { t->state = v; funk_mac_wert(v); }
  };
  Call make_call() { return Call{this, ""}; }
} funk_mac;
float raumtemp_f();
float feuchte_f();
Tpl raumtemp{raumtemp_f}, feuchte{feuchte_f};

void funk_mac_wert(const string &x) {
#include "funk_mac_wert.inc"
}
float raumtemp_f() {
#include "funk_raumtemp.inc"
}
float feuchte_f() {
#include "funk_feuchte.inc"
}
void empfang(const Geraet &x) {
#include "funk_empfang.inc"
}
void sekunde() {
#include "funk_sekunde.inc"
}
// Text in der Weboberfläche setzen (wie text.set / REST)
void mac_setzen(const string &s) { auto c = funk_mac.make_call(); c.set_value(s); c.perform(); }
// Zeit laufen lassen, jede Sekunde das interval-Lambda
// und alle 30 s „Raumtemperatur“/„Luftfeuchte“ neu (update_interval 30s wie in der YAML)
void laufen(uint32_t sek) {
  for (uint32_t i = 0; i < sek; i++) {
    MS += 1000;
    sekunde();
    if (MS % 30000 == 0) { raumtemp.update(); feuchte.update(); }
  }
}

// Werbung eines TP357S: Herstellerdaten mit Firmenkennung (niedriges Byte = Byte 0) und Nutzdaten
Geraet tp(uint64_t adr, int rssi, float temp, int feuchte, int akku_bits, const char *name = "TP357S (2B54)") {
  const int16_t t10 = (int16_t) lroundf(temp * 10);
  const uint8_t d0 = 0xC2;                       // Byte 0 ist bei ThermoPro beliebig
  const uint16_t firma = (uint16_t) (d0 | ((t10 & 0xFF) << 8));
  return Geraet{adr, rssi, name, {{UUID{firma}, {(uint8_t) ((t10 >> 8) & 0xFF), (uint8_t) feuchte, (uint8_t) (0x20 | akku_bits), 0x0B, 0x01}}}};
}
int zustand() {
  const bool an = funk_sw.state;
  return hz::funk_zustand(an, hz::mac_zahl(funk_mac.state) != 0, hz::funk_frisch(an, funk_ms, millis()));
}

int main() {
  // ---------- 1. Dekodierung ----------
  {
    // Beispiel aus einer echten TP357-Werbung: C2 CC 00 2A 22 0B 01 (Firmenkennung C2 CC = 0xCCC2)
    const uint8_t p[] = {0x00, 0x2A, 0x22, 0x0B, 0x01};
    float t, h; int a;
    ok(hz::tp_lesen(0xCCC2, p, sizeof p, t, h, a) && nah(t, 20.4f) && nah(h, 42) && a == 100,
       "Beispiel C2 CC 00 2A 22 0B 01 -> 20,4 °C, 42 %, Batterie 100 %");
    const uint8_t m[] = {0xFF, 0x37, 0x01, 0x0B};      // -5,3 °C = 0xFFCB: Byte 1 = 0xCB (Firmenkennung hoch), Byte 2 = 0xFF
    ok(hz::tp_lesen(0xCB00, m, sizeof m, t, h, a) && nah(t, -5.3f) && nah(h, 55) && a == 50, "Minusgrade -5,3 °C, Batterie 50 %");
    const uint8_t ff[] = {0xFF, 0xFF, 0x00, 0x00};
    ok(hz::tp_lesen(0xFF00, ff, sizeof ff, t, h, a) && std::isnan(t) && std::isnan(h) && a == 1 && !hz::tp_plausibel(t, h),
       "0xFF FF FF = kein Messwert, Batterie schwach 1 %");
    const uint8_t kurz[] = {0x00, 0x2A, 0x22};
    ok(!hz::tp_lesen(0xCCC2, kurz, sizeof kurz, t, h, a), "zu kurz (5 Byte) abgelehnt");
    uint8_t lang[23] = {0};
    ok(!hz::tp_lesen(0xCCC2, lang, sizeof lang, t, h, a), "zu lang (25 Byte) abgelehnt");
    ok(hz::tp_name_passt("TP357S (2B54)") && hz::tp_name_passt("TP357") && !hz::tp_name_passt("TP960") &&
       !hz::tp_name_passt("") && !hz::tp_name_passt(nullptr), "Name TP3… passt, TP96 / leer nicht");
    ok(!hz::tp_plausibel(85.0f, 40) && !hz::tp_plausibel(20.0f, 140) && hz::tp_plausibel(-10.0f, 0), "Plausibilität");
  }
  {
    const uint64_t m = hz::mac_zahl("a4:c1:38:2b:54:0e");
    ok(m == 0xA4C1382B540EULL && hz::mac_text(m) == "A4:C1:38:2B:54:0E", "MAC Text <-> Zahl (Reihenfolge wie address_uint64)");
    ok(hz::mac_zahl("A4-C1-38-2B-54-0E") == m && hz::mac_zahl("A4C1382B540E") == m, "MAC mit - oder ohne Trenner");
    ok(hz::mac_zahl("") == 0 && hz::mac_zahl("A4:C1:38:2B:54") == 0 && hz::mac_zahl("A4:C1:38:2B:54:0E:11") == 0 &&
       hz::mac_zahl("xx:c1:38:2b:54:0e") == 0, "leere/ungültige MAC = 0");
    ok(hz::funk_frisch(true, 1000, 1000 + 599000) && !hz::funk_frisch(true, 1000, 1000 + 600000) &&
       !hz::funk_frisch(false, 1000, 2000) && !hz::funk_frisch(true, 0, 2000), "Frische 10 min, aus, nie");
    ok(hz::funk_frisch(true, 0xFFFFFF00u, 0x00001000u), "Frische über den Überlauf von millis()");
    ok(hz::fmt_vor(8) == "vor 8 s" && hz::fmt_vor(840) == "vor 14 min" && hz::fmt_vor(7300) == "vor 2 h", "Zeitangabe „vor …“");
  }

  // ---------- 2. Ablauf mit den Lambdas aus der YAML ----------
  temp_bt.state = 24.5f; temp_bt.hs = true;          // Bedienteil am Ofen: wärmer
  feuchte_bt.state = 35; feuchte_bt.hs = true;
  const uint64_t A = 0xA4C1382B540EULL, B = 0x487E48112233ULL, FREMD = 0x112233445566ULL;
  MS = 5000;
  sekunde();
  raumtemp.update(); feuchte.update();
  ok(zustand() == hz::FUNK_SUCHT && nah(raumtemp.state, 24.5f) && nah(feuchte.state, 35), "Start ohne MAC: sucht, Raumtemperatur vom Bedienteil");

  // Suche: zwei Thermometer, B ist stärker; ein anderes Gerät und eine Werbung ohne Messwert stören nicht
  empfang(Geraet{FREMD, -40, "Mi Band", {{UUID{0x0157}, {1, 2, 3, 4, 5, 6}}}});
  empfang(tp(A, -72, 20.4f, 42, 2));
  laufen(3);
  empfang(tp(B, -61, 19.0f, 50, 2, "TP357S (2233)"));
  empfang(Geraet{FREMD, -30, "TP357S (5566)", {{UUID{0xFFC2}, {0xFF, 0xFF, 0x22, 0x0B, 0x01}}}});   // kein Messwert
  laufen(10);
  ok(funk_mac.state.empty() && zustand() == hz::FUNK_SUCHT, "nach 13 s noch keine Übernahme (Suche 15 s)");
  laufen(3);
  ok(funk_mac.state == "48:7E:48:11:22:33", "nach 15 s das stärkste Thermometer übernommen: " + funk_mac.state);
  ok(zeige_hinweis.a == "Funk-Thermometer" && zeige_hinweis.b == "gefunden", "Hinweis am Display „Funk-Thermometer gefunden“");
  ok(zustand() == hz::FUNK_WEG && nah(raumtemp.state, 24.5f), "übernommen, aber noch kein Wert seitdem: Bedienteil");

  // Werte von B kommen an, A wird ignoriert
  empfang(tp(A, -72, 30.0f, 10, 2));
  ok(std::isnan(funk_temp), "fremdes Thermometer A wird ignoriert");
  empfang(tp(B, -63, 21.7f, 48, 1));
  laufen(1);
  ok(zustand() == hz::FUNK_OK && nah(raumtemp.state, 21.7f) && nah(feuchte.state, 48) && funk_akku == 50 && funk_rssi == -63,
     "Werte von B: Raumtemperatur 21,7 °C, Luftfeuchte 48 %, Batterie 50 %, -63 dBm");
  empfang(Geraet{B, -64, "", tp(B, -64, 21.9f, 47, 2).md});
  ok(nah(funk_temp, 21.9f), "mit bekannter MAC auch ohne Namen angenommen");
  laufen(9 * 60);
  raumtemp.update();
  ok(zustand() == hz::FUNK_OK && nah(raumtemp.state, 21.9f), "9 min ohne Empfang: Wert gilt noch");
  const int status_vorher = status_senden.n;
  laufen(61);
  ok(zustand() == hz::FUNK_WEG && nah(raumtemp.state, 24.5f) && nah(feuchte.state, 35),
     "10 min ohne Empfang: kein Signal, Raumtemperatur wieder vom Bedienteil");
  ok(status_senden.n > status_vorher, "Zustandswechsel schickt den Status an die Weboberfläche");
  ok(hz::funk_zustand_text(zustand(), funk_ms, millis(), false) == "kein Signal, letzter Wert vor 10 min", "Text im Web „kein Signal, letzter Wert vor 10 min“");
  empfang(tp(B, -60, 22.3f, 46, 2));
  laufen(1);
  ok(zustand() == hz::FUNK_OK && nah(raumtemp.state, 22.3f), "Empfang wieder da: sofort zurück auf das Funk-Thermometer");

  // MAC von Hand, andere Schreibweise
  mac_setzen("a4-c1-38-2b-54-0e");
  ok(funk_mac.state == "A4:C1:38:2B:54:0E", "MAC von Hand wird einheitlich gespeichert: " + funk_mac.state);
  ok(funk_ms == 0 && std::isnan(funk_temp) && zustand() == hz::FUNK_WEG && nah(raumtemp.state, 24.5f),
     "neue MAC: Werte des alten Geräts gelten nicht mehr, sofort Bedienteil");
  empfang(tp(B, -60, 22.3f, 46, 2));
  empfang(tp(A, -70, 20.1f, 44, 2));
  laufen(30);
  ok(zustand() == hz::FUNK_OK && nah(raumtemp.state, 20.1f), "jetzt zählt A (spätestens nach 30 s)");
  mac_setzen("Quatsch");
  ok(zustand() == hz::FUNK_SUCHT, "ungültige MAC: sucht wieder");

  // „Funk neu suchen“ = Text leeren; Schalter aus
  mac_setzen("A4:C1:38:2B:54:0E");
  empfang(tp(A, -70, 20.6f, 44, 2));
  funk_sw.state = false;
  laufen(1);
  ok(zustand() == hz::FUNK_AUS && nah(raumtemp.state, 24.5f), "Schalter aus: Raumtemperatur vom Bedienteil");
  const float vorher = funk_temp;
  empfang(tp(A, -70, 25.0f, 44, 2));
  ok(nah(funk_temp, vorher), "Schalter aus: Empfang wird nicht ausgewertet");
  funk_sw.state = true;
  mac_setzen("");
  laufen(1);
  ok(zustand() == hz::FUNK_SUCHT && funk_mac.state.empty(), "neu suchen: Feld leer, sucht");
  empfang(tp(A, -70, 20.6f, 44, 2));
  laufen(16);
  ok(funk_mac.state == "A4:C1:38:2B:54:0E", "neu gesucht und wieder gefunden");

  // Bedienteil ohne SHT40 und kein Funk: leer
  funk_sw.state = false; temp_bt.hs = false; temp_bt.state = NAN;
  raumtemp.update();
  ok(std::isnan(raumtemp.state), "weder Funk noch SHT40: Raumtemperatur leer (Display „--°“)");

  printf("\n%d Prüfungen, %d Fehler\n", pruef, fehler);
  return fehler ? 1 : 0;
}
