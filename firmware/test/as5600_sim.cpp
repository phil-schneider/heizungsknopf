// Simulation der AS5600-Logik aus heizung.yaml (Lambda-Texte werden unverändert eingebunden)
// Aufruf im Ordner firmware/test:
//   python3 as5600_extract.py && g++ -std=c++17 -o as5600_sim as5600_sim.cpp
//   for s in ohne erst neustart neustart_hand neustart_weit anschlag kein_magnet; do ./as5600_sim $s; done
//   ("erst" schreibt flash.txt, die Neustart-Szenarien lesen es; jedes Szenario endet mit Rückgabewert 0 = ok)
#include "../heizung_logik.h"
#include <cstdio>
#include <cstdlib>
#include <string>
#include <cmath>
#include <functional>
using namespace std;
#define id(x) x
#define ESP_LOGI(tag, ...) do{ printf("  [%6.2fs] I %s: ", T/1000.0, tag); printf(__VA_ARGS__); printf("\n"); }while(0)
#define ESP_LOGW(tag, ...) do{ printf("  [%6.2fs] W %s: ", T/1000.0, tag); printf(__VA_ARGS__); printf("\n"); }while(0)
namespace i2c { enum { ERROR_OK = 0, ERROR_NAK = 2 }; }
static uint32_t T = 0;            // ms
uint32_t millis() { return T; }

// ---------- Physik ----------
struct Welt {
  bool sensor_da = true, magnet = true;
  int raw0 = 3000, dirphys = -1;      // so herum sitzt der Sensor
  double pr = 700;                    // echte Stellung (Schritte ab Anschlag 7, Richtung 1 positiv)
  double klemm_ab = 1e9;              // Richtung 1: Knopf bleibt hier stecken (schwere Stelle)
  int raw() const { long v = lround(raw0 + dirphys * pr * 2.56); return (int)(((v % 4096) + 4096) % 4096); }
} W;

struct Sw { bool state; };
struct Num { float state; };
Sw as_sw{true}, testmodus{false}, richtung_inv{false}, cfg_as_hand{true}, cfg_as_korr{true}, zeitplan{true};
// Uhr (ab 1.10.0 fragt die Handerkennung, ob der Plan gerade auf „Manuell“ steht): hier ohne Uhrzeit
struct SimZeit { int day_of_week = 1, hour = 0, minute = 0; bool is_valid() const { return false; } };
struct SimUhr { SimZeit now() const { return {}; } } uhr;
Num cfg_as_schwelle{4}, cfg_p7{30}, cfg_schritte{211}, cfg_max{1500}, cfg_tempo_runter{150}, cfg_tempo_hoch{300};
struct Bus { int write_readv(uint8_t adr, const uint8_t *w, size_t wn, uint8_t *r, size_t rn) {
  if (!W.sensor_da || adr != 0x36) return i2c::ERROR_NAK;
  if (w[0] == 0x0B) { r[0] = W.magnet ? 0x20 : 0x00; return 0; }
  if (w[0] == 0x0C) { int v = W.raw(); r[0] = v >> 8; r[1] = v & 0xFF; return 0; }
  return 0; } } bus_obj; Bus *bus_a = &bus_obj;
struct Stepper {
  int32_t current_position = 0, target_position = 0; float spd = 300; double acc = 0;
  bool has_reached_target() { return current_position == target_position; }
  void set_target(int32_t t) { target_position = t; }
  void report_position(int32_t p) { current_position = p; }
  void set_max_speed(float s) { spd = s; }
  void tick() {   // 1 ms
    if (has_reached_target()) return;
    acc += spd / 1000.0;
    while (acc >= 1 && !has_reached_target()) {
      acc -= 1;
      const int d = target_position > current_position ? 1 : -1;
      current_position += d;
      const double np = W.pr - d;   // sg = +1: C = -P
      if (np < 0) continue;                         // Anschlag 7: Motor rutscht durch
      if (np > 2030) continue;                      // Anschlag ✱
      if (d < 0 && np > W.klemm_ab) continue;       // schwere Stelle: Schrittverlust
      W.pr = np;
    }
  }
} knob;

// ---------- Globals wie in der YAML ----------
int as_status = -1, as_raw = 0; int32_t as_summe = 0; bool as_gueltig = false, as_aktiv = false, as_boot_ok = false;
int32_t as_null = 0; int as_dir = 0; bool as_kal = false; int pos_gespeichert = 0; int as_abw = 0;
bool fahrt_aktiv = false; int fahrt_p0 = 0; int32_t fahrt_s0 = 0; int as_versuche = 0, as_verluste = 0, hand_zaehler = 0;
bool hand_aktiv = false, as_blockiert = false; int as_ref_phase = 0; uint32_t as_ref_t0 = 0; int32_t as_ref_s0 = 0; bool as_anschlag = false;
bool homed = false, homing_laeuft = false, manuell = false; int stufe_hs = 2, basis_hs = 2; /* Halbstufen (ab 1.4.0) */ uint32_t boost_ende = 0, urlaub_ende = 0;
string hinweis;
struct Script { function<void()> f; void execute() { f(); } };
void motor_fahren_f() {
#include "motor_fahren.inc"
}
Script motor_fahren{motor_fahren_f};
Script neu_berechnen{[] { int neu = basis_hs; bool geaendert = neu != stufe_hs; if (geaendert) { hand_aktiv = false; as_blockiert = false; } stufe_hs = neu; motor_fahren.execute(); }};
Script status_senden{[] {}};
struct Hinweis { void execute(const string &a, const string &b) { hinweis = a + " / " + b; printf("  [%6.2fs] HINWEIS: %s\n", T/1000.0, hinweis.c_str()); } } zeige_hinweis;
void poll() {
#include "poll.inc"
}
void manuell_setzen(int s) { hand_aktiv = false; as_blockiert = false; as_versuche = 0; basis_hs = s; manuell = true; neu_berechnen.execute(); motor_fahren.execute(); }

void lauf(uint32_t ms) { for (uint32_t i = 0; i < ms; i++) { T++; knob.tick(); if (T % 20 == 0) poll(); } }
bool warte(function<bool()> c, uint32_t max) { for (uint32_t i = 0; i < max; i++) { if (c()) return true; lauf(1); } return false; }

// Referenzfahrt wie im YAML-Skript homing_ablauf (mit Sensor)
void homing() {
  homed = false; homing_laeuft = true; hand_aktiv = false; as_blockiert = false; fahrt_aktiv = false; as_versuche = 0; as_anschlag = false; as_ref_phase = 0;
  const int sg = 1;
  if (as_sw.state && as_gueltig && hz::as_nutzbar(as_status)) {
    as_ref_phase = 1; as_ref_s0 = as_summe; knob.set_max_speed(250); knob.report_position(0); knob.set_target(-sg * 150);
    warte([] { return knob.has_reached_target(); }, 5000); lauf(200);
    const int32_t ds = as_summe - as_ref_s0;
    if (abs(ds) > 190) as_dir = ds > 0 ? 1 : -1; else printf("  Richtung nicht erkannt\n");
  }
  knob.set_max_speed(250); knob.report_position(0); knob.set_target(sg * 2350); as_anschlag = false; as_ref_t0 = millis(); as_ref_phase = 2;
  uint32_t t0 = T;
  warte([] { return knob.has_reached_target() || as_anschlag; }, 60000);
  if (as_anschlag && !knob.has_reached_target()) { knob.set_target(knob.current_position); }
  printf("  Referenzfahrt Richtung 7: %.1f s, Anschlag per Sensor: %s\n", (T - t0) / 1000.0, as_anschlag ? "ja" : "nein");
  lauf(300);
  const bool fertig = knob.has_reached_target();
  knob.report_position(0); knob.set_target(0); knob.set_max_speed(300);
  homed = fertig; homing_laeuft = false; as_ref_phase = 0;
  if (fertig && as_sw.state && as_gueltig && hz::as_nutzbar(as_status)) { as_null = as_summe; as_kal = true; pos_gespeichert = 0; }
  motor_fahren.execute();
}
// Start wie start_motor
void start() {
  warte([] { return !as_sw.state || as_status == hz::AS_FEHLT || as_status == hz::AS_KEIN_MAGNET || as_gueltig; }, 3000);
  if (as_sw.state && as_boot_ok && as_aktiv) {
    const int p = hz::as_pos(as_summe, as_null, as_dir);
    knob.report_position(-p); knob.set_target(-p); homed = true;
    printf("  Start ohne Referenzfahrt bei %d\n", p);
    motor_fahren.execute();
  } else { printf("  Start mit Referenzfahrt\n"); homing(); }
}
int fails = 0;
void pruef(bool c, const char *t) { printf("%s %s\n", c ? "  OK  " : "  FEHLER", t); if (!c) fails++; }
int pm() { return -knob.current_position; }
int ziel(int s) { return hz::schritte_fuer_stufe(s, 30, 211, 1500); }

void speichern() { FILE *f = fopen("flash.txt", "w"); fprintf(f, "%d %d %d %d %d %d %.1f\n", as_null, as_dir, as_kal, pos_gespeichert, stufe_hs, basis_hs, W.pr); fclose(f); }
void laden(double pr) { FILE *f = fopen("flash.txt", "r"); int k; double alt; if (fscanf(f, "%d %d %d %d %d %d %lf", &as_null, &as_dir, &k, &pos_gespeichert, &stufe_hs, &basis_hs, &alt) != 7) exit(9); as_kal = k; fclose(f); W.pr = pr < 0 ? alt : pr; }

int main(int argc, char **argv) {
  string sz = argc > 1 ? argv[1] : "";
  if (sz == "ohne") {
    W.sensor_da = false; W.pr = 700;
    lauf(100); start();
    pruef(as_status == hz::AS_FEHLT && !as_aktiv, "ohne Sensor: nicht gefunden, nicht aktiv");
    pruef(homed && fabs(W.pr - 0) < 1 && false == as_kal, "ohne Sensor: Referenzfahrt wie bisher (bis zum Anschlag)");
    stufe_hs = 2; basis_hs = 2; manuell_setzen(6); lauf(15000);
    pruef(pm() == ziel(6) && fabs(W.pr - ziel(6)) < 1, "ohne Sensor: Stufe 3 angefahren");
    W.pr += 200; lauf(5000);
    pruef(stufe_hs == 6 && hand_zaehler == 0 && pm() == ziel(6), "ohne Sensor: Drehen von Hand wird (wie bisher) nicht bemerkt");
    return fails;
  }
  if (sz == "erst") {
    hz::parse_tag(0, "06:00=5 22:00=2");
    W.pr = 700; lauf(100);
    pruef(as_status == hz::AS_OK, "Sensor gefunden");
    start();
    pruef(as_kal && as_dir == W.dirphys, "Referenzfahrt kalibriert, Richtung gelernt");
    pruef(homed && fabs(W.pr) < 2 && abs(hz::as_pos(as_summe, as_null, as_dir)) <= 1, "Nullpunkt = Anschlag 7");
    stufe_hs = 14; basis_hs = 14; manuell_setzen(6); lauf(15000);
    pruef(pm() == ziel(6) && fabs(W.pr - ziel(6)) < 1 && as_verluste == 0, "Stufe 3 angefahren, keine Abweichung");
    lauf(2000); pruef(pos_gespeichert == ziel(6), "Position gespeichert");
    // von Hand auf Stufe 5 (+15 Schritte daneben)
    printf("  -> von Hand drehen\n");
    for (int i = 0; i < 60; i++) { W.pr -= (ziel(6) - ziel(10) + 15) / 60.0; lauf(10); }
    lauf(1000);
    pruef(stufe_hs == 6 && hand_zaehler == 0, "während des Drehens noch nichts übernommen");
    lauf(1200);
    pruef(stufe_hs == 10 && hand_aktiv && hand_zaehler == 1 && manuell, "nach 1,5 s Ruhe: Stufe 5 von Hand übernommen");
    pruef(knob.has_reached_target() && abs(pm() - (int) lround(W.pr)) <= 1, "Motor fährt nicht nach, Position = Handstellung");
    lauf(5000); pruef(knob.has_reached_target() && hand_zaehler == 1, "danach Ruhe");
    // Taste: Stufe 4 -> fährt exakt
    manuell_setzen(8); lauf(15000);
    pruef(!hand_aktiv && pm() == ziel(8) && fabs(W.pr - ziel(8)) < 1, "Taste Stufe 4: exakt angefahren");
    // ab 1.4.0: halbe Stufe
    manuell_setzen(9); lauf(15000);
    pruef(stufe_hs == 9 && pm() == ziel(9) && fabs(W.pr - ziel(9)) < 1, "Stufe 4½: halbe Schrittzahl, exakt angefahren");
    pruef(abs((ziel(8) - ziel(9)) - 106) <= 1 && abs((ziel(9) - ziel(10)) - 105) <= 1, "Halbstufe = halbe „Schritte je Stufe“ (211 -> 105/106)");
    // von Hand eine halbe Stufe weiter (Richtung 5)
    for (int i = 0; i < 40; i++) { W.pr -= (ziel(9) - ziel(10) + 8) / 40.0; lauf(10); }
    lauf(2500);
    pruef(stufe_hs == 10 && hand_aktiv && hand_zaehler == 2, "von Hand auf 5 gedreht: als Stufe 5 übernommen");
    manuell_setzen(8); lauf(15000);
    pruef(pm() == ziel(8), "zurück auf Stufe 4");
    // Schrittverlust: schwere Stelle
    printf("  -> Stufe 1 mit Klemmstelle bei 1100\n");
    W.klemm_ab = 1100; manuell_setzen(2); lauf(40000);
    pruef(as_verluste == 3 && as_blockiert, "3 Versuche, dann 'Motor blockiert?'");
    pruef(abs(pm() - 1100) <= 2 && knob.has_reached_target(), "Motorposition auf echte Stellung korrigiert, Ruhe");
    lauf(60000); pruef(as_verluste == 3, "kein weiteres Rattern");
    W.klemm_ab = 1e9; manuell_setzen(4); lauf(20000);
    pruef(!as_blockiert && pm() == ziel(4) && fabs(W.pr - ziel(4)) < 1, "neue Stufe: Blockade aufgehoben, Stufe 2 erreicht");
    // einmalige Klemme -> Nachfahren klappt
    W.klemm_ab = 1150; manuell_setzen(2); warte([] { return as_verluste == 4; }, 20000); W.klemm_ab = 1e9; lauf(20000);
    pruef(!as_blockiert && as_verluste == 4 && pm() == ziel(2) && fabs(W.pr - ziel(2)) < 1, "einmal hängengeblieben: nachgefahren (langsamer), Stufe 1 erreicht");
    lauf(2000); speichern();
    return fails;
  }
  if (sz == "neustart" || sz == "neustart_hand" || sz == "neustart_weit") {
    double d = sz == "neustart" ? 0 : (sz == "neustart_hand" ? -150 : -700);
    FILE *f = fopen("flash.txt", "r"); double alt; int a,b,c,e,g,h; fscanf(f, "%d %d %d %d %d %d %lf", &a,&b,&c,&e,&g,&h,&alt); fclose(f);
    laden(alt + d);
    lauf(100); start();
    if (sz != "neustart_weit") {
      pruef(homed && as_boot_ok, "Neustart: keine Referenzfahrt");
      pruef(abs(pm() - (int) lround(W.pr)) <= 1, "Stellung aus dem Sensor stimmt");
      lauf(3000);
      if (sz == "neustart") pruef(knob.has_reached_target() && fabs(W.pr - ziel(stufe_hs)) < 1, "bleibt auf der Stufe");
      else pruef(hand_zaehler == 0 && fabs(W.pr - ziel(stufe_hs)) < 1, "bei ausgeschaltetem ESP verdreht: fährt auf die gespeicherte Stufe zurück");
    } else {
      pruef(!as_boot_ok && homed && fabs(W.pr) < 2, "zu weit verdreht: Referenzfahrt statt falscher Umdrehung");
    }
    return fails;
  }
  if (sz == "anschlag") {   // Referenzfahrt, Knopf steht schon am Anschlag 7
    W.pr = 0; lauf(100); start();
    pruef(as_kal && homed && fabs(W.pr) < 1, "am Anschlag gestartet: kalibriert");
    printf("  Richtung nach Referenz: %d\n", as_dir);
    stufe_hs = 14; basis_hs = 14; manuell_setzen(4); lauf(20000);
    pruef(as_dir == W.dirphys && fabs(W.pr - ziel(4)) < 1, "Richtung spätestens nach der ersten Fahrt bekannt");
    return fails;
  }
  if (sz == "kein_magnet") {
    W.magnet = false; W.pr = 500; lauf(100); start();
    pruef(as_status == hz::AS_KEIN_MAGNET && !as_aktiv && homed && !as_kal, "Sensor ohne Magnet: Betrieb wie ohne Sensor");
    return fails;
  }
  printf("Szenario?\n"); return 2;
}
