// Test Modus Wochenplan / Manuell (ab 1.8.0) und Wechsel „Manuell“ im Plan (ab 1.10.0): bindet die Lambda-Texte aus heizung.yaml unverändert ein
// (neu_berechnen, manuell_setzen, urlaub_setzen, ab 1.11.0 taste, Minutentakt on_time) und lässt die Uhr minutenweise laufen.
// Aufruf im Ordner firmware/test:
//   python3 modus_extract.py && g++ -std=c++17 -o modus_test modus_test.cpp && ./modus_test
// Rückgabewert 0 = alle Prüfungen ok.
#include "../heizung_logik.h"
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <ctime>
#include <functional>
#include <string>
using namespace std;
#define id(x) x

// ---------- Nachbildung der ESPHome-Teile ----------
static time_t JETZT = 0;
struct Zeit {
  bool ok; int day_of_week, hour, minute; time_t timestamp;
  bool is_valid() const { return ok; }
};
struct Uhr {
  bool gueltig = true;
  Zeit now() const {
    struct tm v; localtime_r(&JETZT, &v);
    return Zeit{gueltig, v.tm_wday + 1, v.tm_hour, v.tm_min, JETZT};   // ESPHome: 1 = Sonntag
  }
} uhr;
struct Sw { bool state; function<void(bool)> f = {}; void turn_on() { state = true; if (f) f(true); } void turn_off() { state = false; if (f) f(false); } };
struct Num { float state; };
struct NumPub { float state = 0; bool hs = false; bool has_state() const { return hs; } void publish_state(float v) { state = v; hs = true; } };
struct Script { function<void()> f; void execute() { f(); } bool is_running() const { return false; } };
struct ScriptI { function<void(int)> f; void execute(int v) { f(v); } };
struct Zeitw { int hour, minute; };
struct Sensor { float state = 20.5f; bool has_state() const { return true; } } raumtemp;
struct BSensor { bool state = false; } brenner;
struct TSensor { string state; bool hs = false; bool has_state() const { return hs; } void publish_state(const string &s) { state = s; hs = true; } } verlauf_ts;
struct { int n = 0; void execute() { n++; } } login_zurueck;   // ab 1.14.0
struct Hinweis { string a, b; void execute(const string &x, const string &y) { a = x; b = y; } } zeige_hinweis;

void modus_f(bool an);
Sw zeitplan{true, modus_f}, testmodus{false}, ref_taeglich{false};
Num cfg_urlaub_stufe{1}, cfg_boost_stufe{7};
NumPub stufe_num;
Zeitw urlaub_zeit{12, 0}, ref_zeit{3, 30};
int basis_hs = 2, stufe_hs = 2, ziel_hs = 2, as_versuche = 0, ui_mode = 0;
bool manuell = false, hand_aktiv = false, as_blockiert = false, homing_laeuft = false, as_aktiv = false;
uint32_t boost_ende = 0, urlaub_ende = 0;
uint32_t letzte_eingabe = 0;
int disp = 2, menu_idx = 0, info_seite = 0, edit_tage = 7, testfahrt = 0;
bool hinweis_aktiv = false;
uint32_t millis() { return 0; }
// Speicher im Flash (ab 1.8.0 direkt im Minutentakt statt globals): hier ohne Wirkung
struct ESPPreferenceObject { template<class T> bool load(T *) { return false; } template<class T> bool save(const T *) { return true; } };
struct Prefs { template<class T> ESPPreferenceObject make_preference(uint32_t) { return {}; } } prefs_obj;
Prefs *global_preferences = &prefs_obj;
uint32_t fnv1_hash(const char *) { return 1; }
int fahrten = 0;

void neu_berechnen_f();
void manuell_setzen_f(int neue_hs);
void urlaub_setzen_f(int tage);
Script neu_berechnen{neu_berechnen_f}, motor_fahren{[] { fahrten++; }}, status_senden{[] {}},
    display_ruhe{[] {}}, wake_display{[] {}}, homing{[] {}};

void neu_berechnen_f() {
#include "neu_berechnen.inc"
}
void manuell_setzen_f(int neue_hs) {
#include "manuell_setzen.inc"
}
void urlaub_setzen_f(int tage) {
#include "urlaub_setzen.inc"
}
void minute_f() {
#include "on_time.inc"
}
// Schalter „Zeitplan“ wie in der YAML: on_turn_on / on_turn_off
void modus_f(bool) { manuell = false; neu_berechnen.execute(); }
void modus(bool wochenplan) { if (wochenplan) zeitplan.turn_on(); else zeitplan.turn_off(); }
// Tasten am Bedienteil (ab 1.11.0): 1 PLUS, 2 MINUS, 3 beide
ScriptI manuell_setzen{manuell_setzen_f}, urlaub_setzen{urlaub_setzen_f}, test_fahren{[](int g) { testfahrt += g; }},
    boost_start{[](int m) { boost_ende = (uint32_t) JETZT + m * 60; neu_berechnen.execute(); }};
void taste_f(int k) {
#include "taste.inc"
}

// ---------- Ablauf ----------
static int fehler = 0, pruef = 0;
static string zeit_txt() { char b[32]; struct tm v; localtime_r(&JETZT, &v); strftime(b, sizeof b, "%a %H:%M", &v); return b; }
static void erwarte(const char *was, int hs_ist, int hs_soll) {
  pruef++;
  const bool ok = hs_ist == hs_soll;
  if (!ok) fehler++;
  printf("  %s %-58s %s: %s (soll %s)\n", ok ? "ok " : "FEHLER", was, zeit_txt().c_str(), hz::hs_text(hs_ist).c_str(),
         hz::hs_text(hs_soll).c_str());
}
static void bis(int tag_ab_start, int hh, int mm) {     // Uhr minutenweise bis zu diesem Zeitpunkt laufen lassen
  extern time_t START;
  const time_t ziel = START + tag_ab_start * 86400 + hh * 3600 + mm * 60;
  while (JETZT < ziel) { JETZT += 60; minute_f(); }
}
time_t START;

int main() {
  setenv("TZ", "CET-1CEST,M3.5.0,M10.5.0/3", 1); tzset();
  struct tm m = {}; m.tm_year = 2027 - 1900; m.tm_mon = 0; m.tm_mday = 4; m.tm_isdst = -1;   // Mo 04.01.2027 00:00
  START = mktime(&m);
  JETZT = START;
  const char *PLAN = "06:00=5 08:30=2 17:00=5 22:30=1";
  for (int d = 0; d < 7; d++) hz::parse_tag(d, PLAN);
  neu_berechnen.execute();

  puts("Modus Wochenplan:");
  bis(0, 7, 0);   erwarte("Plan 06:00 = 5", stufe_hs, 10);
  bis(0, 7, 10);  manuell_setzen_f(6); erwarte("Taste auf 3", stufe_hs, 6);
  bis(0, 8, 29);  erwarte("bis zum Wechsel bleibt 3", stufe_hs, 6);
  bis(0, 8, 30);  erwarte("Wechsel 08:30 übersteuert: 2", stufe_hs, 4);

  puts("Modus Manuell:");
  bis(0, 9, 0);   modus(false); erwarte("umschalten: Stufe bleibt", stufe_hs, 4);
  bis(0, 9, 5);   manuell_setzen_f(8); erwarte("Taste auf 4", stufe_hs, 8);
  bis(0, 17, 0);  erwarte("Wechsel 17:00 verstellt nichts", stufe_hs, 8);
  bis(1, 8, 30);  erwarte("auch nicht über Nacht und am nächsten Tag", stufe_hs, 8);
  boost_ende = (uint32_t) JETZT + 3600; neu_berechnen.execute();
  erwarte("Boost: Stufe 7", stufe_hs, 14);
  erwarte("Boost: Stufe danach (Status „b“) = 4", ziel_hs, 8);
  bis(1, 9, 31);  erwarte("nach dem Boost wieder 4", stufe_hs, 8);

  puts("Modus Manuell mit Urlaub:");
  bis(1, 10, 0);  urlaub_setzen_f(2); erwarte("Urlaub: Urlaubsstufe 1", stufe_hs, 2);
  bis(2, 17, 0);  erwarte("Planwechsel im Urlaub verstellt nichts", stufe_hs, 2);
  bis(3, 12, 0);  erwarte("Urlaub zu Ende: zuletzt gewählte Stufe 4", stufe_hs, 8);
  urlaub_setzen_f(1); bis(3, 16, 0); manuell_setzen_f(7); erwarte("im Urlaub von Hand auf 3,5", stufe_hs, 7);
  bis(3, 22, 30); erwarte("Planwechsel 17:00/22:30 setzt nicht zurück", stufe_hs, 7);
  bis(4, 12, 0);  erwarte("Urlaub zu Ende: bleibt 3,5", stufe_hs, 7);
  urlaub_setzen_f(1); bis(4, 13, 0); urlaub_setzen_f(0); erwarte("Urlaub von Hand beendet: wieder 3,5", stufe_hs, 7);

  puts("Zurück auf Wochenplan:");
  bis(4, 14, 0);  modus(true); erwarte("umschalten: sofort Planstufe 2", stufe_hs, 4);
  bis(4, 17, 0);  erwarte("Wechsel 17:00 = 5", stufe_hs, 10);
  bis(4, 18, 0);  urlaub_setzen_f(1); erwarte("Urlaub im Wochenplan: 1", stufe_hs, 2);
  bis(5, 12, 0);  erwarte("Urlaub zu Ende: Planstufe 2", stufe_hs, 4);
  bis(5, 13, 0);  manuell_setzen_f(12); bis(5, 16, 59); erwarte("von Hand 6 bis zum Wechsel", stufe_hs, 12);
  bis(5, 17, 0);  erwarte("Wechsel 17:00 übersteuert: 5", stufe_hs, 10);

  // ---------- ab 1.10.0: Wechsel „Manuell“ im Wochenplan ----------
  puts("Plan lesen mit „Manuell“ (ab 1.10.0):");
  hz::parse_tag(0, "22:30=1 17:00=m 06:00=5 08:30=2");
  pruef++; if (!(hz::plan[0].n == 4 && hz::plan[0].w[2].minute == 17 * 60 && hz::plan[0].w[2].stufe == hz::PLAN_MANUELL &&
                 hz::plan[0].w[3].stufe == 2)) { fehler++; puts("  FEHLER sortiert/klein m"); } else puts("  ok  17:00=m gelesen und sortiert");
  hz::parse_tag(0, "06:00=5,17:00=M;22:30=1.5 xx 23:00=9");
  pruef++; if (!(hz::plan[0].n == 3 && hz::plan[0].w[1].stufe == hz::PLAN_MANUELL && hz::plan[0].w[2].stufe == 3)) { fehler++; puts("  FEHLER Trennzeichen"); }
  else puts("  ok  Trennzeichen , ; und ungültige Einträge");
  pruef++; if (hz::stufe_um(0, 18 * 60) != hz::PLAN_MANUELL || !hz::plan_manuell_um(0, 18 * 60) || hz::plan_manuell_um(0, 7 * 60)) { fehler++; puts("  FEHLER stufe_um"); }
  else puts("  ok  stufe_um / plan_manuell_um");
  {
    int t, mi, st_, v;
    pruef++;
    if (!hz::naechster(0, 7 * 60, t, mi, st_, v) || mi != 17 * 60 || st_ != hz::PLAN_MANUELL || hz::plan_text(st_) != "Manuell" ||
        hz::plan_text(7) != "3,5") { fehler++; puts("  FEHLER naechster/plan_text"); }
    else puts("  ok  nächster Wechsel 17:00 = Manuell");
  }

  const char *PLAN_M = "06:00=5 08:30=2 17:00=M 22:30=1";
  for (int d = 0; d < 7; d++) hz::parse_tag(d, PLAN_M);
  puts("Wochenplan mit „17:00=M“:");
  bis(6, 16, 0);  erwarte("So 16:00 Plan 2", stufe_hs, 4);
  bis(6, 17, 0);  erwarte("17:00 Manuell: Stufe bleibt 2", stufe_hs, 4);
  bis(6, 17, 30); manuell_setzen_f(8); erwarte("Taste auf 4", stufe_hs, 8);
  pruef++; if (manuell) { fehler++; puts("  FEHLER im Abschnitt Manuell gilt die Stufe nicht als „geändert“"); }
  else puts("  ok  keine Übersteuerung nötig (Plan verstellt ohnehin nichts)");
  neu_berechnen.execute(); erwarte("neu_berechnen (z. B. Neustart) lässt 4", stufe_hs, 8);
  boost_ende = (uint32_t) JETZT + 1800; neu_berechnen.execute(); erwarte("Boost im Abschnitt Manuell: 7", stufe_hs, 14);
  bis(6, 18, 1);  erwarte("nach dem Boost wieder 4", stufe_hs, 8);
  bis(6, 22, 29); erwarte("bis 22:29 bleibt 4", stufe_hs, 8);
  bis(6, 22, 30); erwarte("22:30 Plan setzt wieder: 1", stufe_hs, 2);
  bis(7, 16, 50); manuell_setzen_f(12); erwarte("Mo 16:50 von Hand 6 (vor dem Abschnitt)", stufe_hs, 12);
  bis(7, 17, 0);  erwarte("17:00 Manuell: 6 bleibt", stufe_hs, 12);
  pruef++; if (manuell) { fehler++; puts("  FEHLER Übersteuerung nicht beendet"); } else puts("  ok  Übersteuerung mit dem Wechsel beendet");
  bis(7, 22, 30); erwarte("22:30 Plan: 1", stufe_hs, 2);

  puts("Urlaub und Moduswechsel im Abschnitt Manuell:");
  bis(8, 17, 10); manuell_setzen_f(9); erwarte("Di 17:10 von Hand 4,5", stufe_hs, 9);
  urlaub_setzen_f(1); erwarte("Urlaub: 1", stufe_hs, 2);
  urlaub_setzen_f(0); erwarte("Urlaub beendet im Abschnitt Manuell: wieder 4,5", stufe_hs, 9);
  modus(false); bis(8, 18, 0); manuell_setzen_f(11); erwarte("Modus Manuell, von Hand 5,5", stufe_hs, 11);
  modus(true); erwarte("zurück auf Wochenplan im Abschnitt Manuell: 5,5 bleibt", stufe_hs, 11);
  bis(8, 22, 30); erwarte("22:30 Plan: 1", stufe_hs, 2);

  puts("Ganzer Tag Manuell (nur „00:00=M“ am Mittwoch):");
  hz::parse_tag(2, "00:00=M");
  bis(9, 7, 0);   manuell_setzen_f(6); erwarte("Mi 07:00 von Hand 3", stufe_hs, 6);
  bis(9, 23, 59); erwarte("bleibt den ganzen Tag 3", stufe_hs, 6);
  bis(10, 6, 0);  erwarte("Do 06:00 Plan: 5", stufe_hs, 10);

  // ---------- ab 1.11.0: Taste im Wochenplan schaltet auf Manuell ----------
  puts("Taste am Bedienteil im Wochenplan (ab 1.11.0):");
  auto ist = [&](const char *was, bool ok) { pruef++; if (!ok) fehler++; printf("  %s %s\n", ok ? "ok " : "FEHLER", was); };
  for (int d = 0; d < 7; d++) hz::parse_tag(d, PLAN);
  bis(10, 7, 0);  erwarte("Wochenplan 5", stufe_hs, 10);
  disp = 0; taste_f(1); ist("Display aus: erster Druck weckt nur", zeitplan.state && stufe_hs == 10); disp = 2;
  taste_f(3); taste_f(2); ui_mode = 0; ist("Menü öffnen und blättern ändert den Modus nicht", zeitplan.state && stufe_hs == 10);
  testmodus.state = true; taste_f(1); ist("Testmodus: Taste fährt nur den Motor", zeitplan.state && testfahrt == 10); testmodus.state = false;
  manuell_setzen_f(12); ist("Web/Drehen: Wochenplan bleibt an", zeitplan.state && manuell);
  bis(10, 8, 30); erwarte("und der Plan übernimmt wieder: 2", stufe_hs, 4);
  taste_f(1);     erwarte("Taste +: 2,5", stufe_hs, 5);
  ist("Modus ist jetzt Manuell", !zeitplan.state && !manuell);
  ist("Hinweis „Manueller Modus / Stufe 2,5“", zeige_hinweis.a == "Manueller Modus" && zeige_hinweis.b == "Stufe 2,5");
  hinweis_aktiv = true; taste_f(1); erwarte("noch einmal +: 3", stufe_hs, 6);
  ist("zweiter Druck blendet den Hinweis aus", !hinweis_aktiv);
  bis(11, 9, 0);  erwarte("Plan verstellt nichts, auch am nächsten Tag", stufe_hs, 6);
  ui_mode = 1; menu_idx = 0; taste_f(3); ist("Menü → Modus: wieder Wochenplan", zeitplan.state); erwarte("Planstufe 2", stufe_hs, 4);
  taste_f(2); taste_f(2); taste_f(2); erwarte("Taste − bis zum Ende: 1", stufe_hs, 2); ist("Manuell", !zeitplan.state);
  modus(true); boost_start.execute(60); erwarte("Boost: 7", stufe_hs, 14);
  taste_f(2);     erwarte("Taste − im Boost: 6,5, Boost endet", stufe_hs, 13); ist("Manuell, kein Boost", !zeitplan.state && boost_ende == 0);
  modus(true); urlaub_setzen_f(1); erwarte("Urlaub: 1", stufe_hs, 2);
  taste_f(1);     erwarte("Taste + im Urlaub: 1,5", stufe_hs, 3); ist("Manuell", !zeitplan.state);
  taste_f(1);     erwarte("noch einmal +: 2", stufe_hs, 4);
  bis(12, 13, 0); erwarte("nach dem Urlaub bleibt 2", stufe_hs, 4);
  bis(12, 17, 0); erwarte("Planwechsel 17:00 verstellt nichts", stufe_hs, 4);
  for (int d = 0; d < 7; d++) hz::parse_tag(d, PLAN_M);
  modus(true); taste_f(1); ist("Abschnitt „Manuell“ im Plan: auch hier auf Manuell", !zeitplan.state);
  const int vor = stufe_hs; bis(12, 22, 30); erwarte("22:30 verstellt nichts", stufe_hs, vor);

  printf("\n%d Prüfungen, %d Fehler\n", pruef, fehler);
  return fehler ? 1 : 0;
}
