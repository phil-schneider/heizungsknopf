// Test der Verlauf-Logik (hz::vl_* in heizung_logik.h, ab 1.7.0)
// Aufruf im Ordner firmware/test:
//   g++ -std=c++17 -Wall -I.. -o verlauf_test verlauf_test.cpp && ./verlauf_test
#include "heizung_logik.h"
#include <cassert>
#include <cstring>
#include <iostream>
#include <vector>
using namespace hz;

static int ab(char c) { const char *p = strchr(VL_ABC, c); return p ? (int) (p - VL_ABC) : -1; }
// dekodiert wie die Weboberfläche: Temperaturen (×10) und Brenner als Text "202,210,," usw.
struct Dek { unsigned long erste; std::string t, b; std::vector<std::pair<unsigned long,int>> ev; };
static Dek dek(const std::string &s) {
  Dek d; size_t a = s.find(';') + 1, b = s.find(';', a), c = s.find(';', b + 1);
  d.erste = std::stoul(s.substr(a, b - a));
  std::string h = s.substr(b + 1, c - b - 1), e = s.substr(c + 1);
  for (size_t i = 0; i + 2 < h.size(); i += 3) {
    if (i) { d.t += ','; d.b += ','; }
    int w = ab(h[i]) * 64 + ab(h[i + 1]), bm = ab(h[i + 2]);
    if (w != 4095) d.t += std::to_string(w - 200);
    if (bm != 63) d.b += std::to_string(bm);
  }
  for (size_t i = 0; i + 3 < e.size(); i += 4)
    d.ev.push_back({d.erste * 60 + ab(e[i]) * 4096 + ab(e[i + 1]) * 64 + ab(e[i + 2]), ab(e[i + 3])});
  return d;
}
static int ok = 0;
#define CHECK(c) do { if (!(c)) { std::cerr << "FEHLER Zeile " << __LINE__ << ": " #c << "\n"; return 1; } ok++; } while (0)
static int anzahl(const std::string &s) { if (s.empty()) return 0; int n = 1; for (char c : s) n += c == ','; return n; }
int main() {
  static VerlaufStd v{}; static VerlaufEv e{}; VerlaufAkku a{};
  CHECK(sizeof(VerlaufStd) == 1012 && sizeof(VerlaufEv) == 804);
  CHECK(vl_text(v, e, a) == "V2;0;;");
  const uint32_t T0 = 1766217600;                     // 20.12.2025 08:00 UTC (volle Stunde)
  // eine Stunde: Temperatur 20,0 und 20,4 abwechselnd, Brenner 15 von 60 Minuten
  for (int m = 0; m < 60; m++) CHECK(!vl_minute(v, a, T0 + m * 60, m % 2 ? 20.4f : 20.0f, true, m < 15));
  CHECK(dek(vl_text(v, e, a)).t == "202" && dek(vl_text(v, e, a)).b == "15");   // laufende Stunde vorläufig
  CHECK(vl_minute(v, a, T0 + 3600, 21.0f, true, false));                             // Stunde fertig
  CHECK(v.letzte == T0 / 3600 && v.temp[v.letzte % VL_STD] == 202 && v.bren[v.letzte % VL_STD] == 15);
  std::string s = vl_text(v, e, a);
  CHECK(dek(s).erste == T0 / 3600 && dek(s).t == "202,210" && dek(s).b == "15,0");
  // Sensor ohne Wert: Stunde ohne Temperatur, Brenner trotzdem
  for (int m = 1; m < 60; m++) vl_minute(v, a, T0 + 3600 + m * 60, NAN, false, true);
  vl_minute(v, a, T0 + 7200, 20.0f, true, false);
  CHECK(v.temp[(T0 / 3600 + 1) % VL_STD] == 210);                                    // eine Minute mit Wert reicht
  CHECK(v.bren[(T0 / 3600 + 1) % VL_STD] == 59);
  // Gerät 5 h aus: Lücke
  a = VerlaufAkku{};
  vl_minute(v, a, T0 + 8 * 3600 + 600, 19.0f, true, false);
  vl_minute(v, a, T0 + 9 * 3600, 19.0f, true, false);
  s = vl_text(v, e, a);
  CHECK(dek(s).t == "202,210,,,,,,,190,190");
  CHECK(dek(s).b == "15,59,,,,,,,0,0");
  // 20 Tage durchlaufen: höchstens 14 Tage + laufende Stunde
  for (uint32_t t = T0 + 9 * 3600; t < T0 + 20 * 86400; t += 60) vl_minute(v, a, t, 18.0f + (t / 3600) % 5, true, (t / 60) % 4 == 0);
  s = vl_text(v, e, a);
  CHECK(anzahl(dek(s).t) == VL_STD && anzahl(dek(s).b) == VL_STD);
  CHECK(dek(s).t.find(",,") == std::string::npos);
  CHECK(dek(s).erste == (T0 + 20 * 86400 - 60) / 3600 - VL_STD + 1);
  CHECK(s.size() == 3 + std::to_string(dek(s).erste).size() + 1 + VL_STD * 3 + 1);
  // Uhr springt zurück: nichts kaputt
  uint32_t l = v.letzte; vl_ablegen(v, l - 5, 100, 1); CHECK(v.letzte == l && v.temp[(l - 5) % VL_STD] != 100);
  // Lücke über 14 Tage: alles leer, nur neuer Wert
  vl_ablegen(v, l + VL_STD + 3, 215, 7);
  a = VerlaufAkku{};
  s = vl_text(v, e, a); CHECK(dek(s).t == "215" && dek(s).b == "7");
  // Stufen
  const uint32_t E = T0;
  CHECK(vl_stufe(e, E, 10)); CHECK(!vl_stufe(e, E + 60, 10)); CHECK(vl_stufe(e, E + 120, 4));
  CHECK(e.n == 2 && (e.e[1] & 15) == 4);
  CHECK(vl_stufe(e, E + 130, 6)); CHECK(e.n == 2 && (e.e[1] & 15) == 6);          // gleiche Minute: ersetzt
  CHECK(vl_stufe(e, E + 140, 10)); CHECK(e.n == 1);                               // Hin und Her in einer Minute
  CHECK(vl_stufe(e, E + 3600, 14));
  { static VerlaufStd leer{}; VerlaufAkku a0{}; s = vl_text(leer, e, a0); }
  { Dek d = dek(s); CHECK(d.ev.size() == 2 && d.ev[1].first == (E + 3600) / 60 && d.ev[1].second == 14 && d.ev[0].second == 10); }
  // 20 Tage mit 8 Wechseln pro Tag: alte fallen weg, der letzte vor dem Fenster bleibt
  for (int d = 0; d < 20; d++) for (int k = 0; k < 8; k++) vl_stufe(e, E + 86400 * (d + 1) + k * 3 * 3600, 2 + (k % 2) * 8);
  const uint32_t jetzt_m = (E + 86400 * 20 + 7 * 3 * 3600) / 60 - VL_EPOCH_MIN;
  CHECK((e.e[0] >> 4) <= jetzt_m - 14 * 1440 && (e.e[1] >> 4) > jetzt_m - 14 * 1440);
  CHECK(e.n <= VL_EV && e.n >= 14 * 8);
  // voll: ältester fällt raus
  static VerlaufEv f{}; for (int i = 0; i < VL_EV + 50; i++) vl_stufe(f, E + i * 60, 2 + i % 2);
  CHECK(f.n == VL_EV && (f.e[VL_EV - 1] & 15) == (2 + (VL_EV + 49) % 2));
  // kaputte Daten aus dem Flash
  static VerlaufEv g{}; g.n = 9999; CHECK(vl_stufe(g, E, 6) && g.n == 1);
  // Zeit vor 2025 (noch keine Uhrzeit): nichts
  static VerlaufEv h{}; CHECK(!vl_stufe(h, 1000, 6) && h.n == 0);
  // ungünstigster Fall: 14 Tage voll + 200 Wechsel; das Ereignis enthält den Text zweimal + ca. 120 Bytes
  { static VerlaufStd w{}; static VerlaufEv x{}; VerlaufAkku y{};
    for (uint32_t t = T0; t < T0 + 15 * 86400; t += 60) { vl_minute(w, y, t, 21.5f, true, true); vl_stufe(x, t, 2 + ((t / 60) % 2)); }
    std::string s2 = vl_text(w, x, y); Dek d = dek(s2);
    CHECK(x.n == VL_EV && d.ev.size() == (size_t) VL_EV && s2.size() * 2 + 200 < 5120);
    CHECK(d.t.find("215") == 0 && d.b.find("60") == 0);
    CHECK(d.ev.back().first == (T0 + 15 * 86400 - 60) / 60 && d.ev.back().second == (int) (2 + ((T0 + 15 * 86400 - 60) / 60) % 2));
    CHECK(d.ev.front().first >= d.erste * 60);
    std::cout << "groesster Text: " << s2.size() << " Zeichen\n"; }
  // Temperatur unter -20 / über 389 wird begrenzt, keine Kollision mit "leer"
  { static VerlaufStd w{}; VerlaufAkku y{}; static VerlaufEv x{}; vl_ablegen(w, 1000, -500, 0); vl_ablegen(w, 1001, 9000, 0);
    CHECK(dek(vl_text(w, x, y)).t == "-200,3894"); }
  // nur Wechsel, noch keine Stunde: erste Stunde aus dem Wechsel
  { static VerlaufStd w{}; VerlaufAkku y{}; static VerlaufEv x{}; vl_stufe(x, T0 + 1800, 9); Dek d = dek(vl_text(w, x, y));
    CHECK(d.erste == T0 / 3600 && d.ev.size() == 1 && d.ev[0].first == (T0 + 1800) / 60 && d.ev[0].second == 9); }
  std::cout << "Verlauf: " << ok << " Pruefungen ok\n";
}
