// Test der Planvorlagen (ab 1.12.0): hz::vorlage_lesen und das Skript vorlage_laden, unverändert aus heizung.yaml.
// Aufruf im Ordner firmware/test:
//   python3 vorlage_extract.py && g++ -std=c++17 -o vorlage_test vorlage_test.cpp && ./vorlage_test
#include "../heizung_logik.h"
#include <functional>
#define id(x) x
#define ESP_LOGW(...)
#define ESP_LOGI(...)
static int fehler = 0, pruef = 0, gerechnet = 0, geschrieben = 0;
static bool plan_sperre = false;
struct Skript { std::function<void()> f; void execute() { f(); } };
extern Skript plan_laden;
struct Text {
  std::string state;
  struct Call { Text *t; std::string v; void set_value(const std::string &x) { v = x; }
    void perform() { t->state = v; geschrieben++; plan_laden.execute(); } };          // on_value -> plan_laden
  Call make_call() { return Call{this, ""}; }
};
static Text tage_[7], vorlage_1, vorlage_2, vorlage_3, vorlage_4, vorlage_5;
static Text *plan_mo = &tage_[0], *plan_di = &tage_[1], *plan_mi = &tage_[2], *plan_do = &tage_[3], *plan_fr = &tage_[4],
            *plan_sa = &tage_[5], *plan_so = &tage_[6];
Skript plan_laden{[] {
  if (plan_sperre) return;
  for (int d = 0; d < 7; d++) hz::parse_tag(d, tage_[d].state);
  gerechnet++;
}};
static void vorlage_laden(int nr) {
#include "vorlage_laden.inc"
}
static void pruefe(bool ok, const char *was) { pruef++; if (!ok) fehler++; printf("  %s %s\n", ok ? "ok    " : "FEHLER", was); }
static std::string z(int minute, int hs) {
  static const char *A = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_";
  const int x = minute * 16 + hs;
  return std::string{A[x >> 12], A[(x >> 6) & 63], A[x & 63]};
}
int main() {
  std::string t[7];
  bool alle = true;
  for (int m = 0; m < 1440; m++)
    for (int hs = 0; hs <= 14; hs++) {
      if (hs == 1) continue;
      char soll[24];
      snprintf(soll, sizeof soll, "%02d:%02d=%s", m / 60, m % 60, hs ? hz::hs_text(hs, false).c_str() : "M");
      alle = alle && hz::vorlage_lesen("X|" + z(m, hs) + "......", t) && t[0] == soll && t[6].empty();
    }
  pruefe(alle, "alle Minuten mit allen Stufen und Manuell");
  std::string max = std::string(40, 'n') + "|", tag, soll;
  for (int i = 0; i < 6; i++) { tag += z(1000 + i, 7); }
  for (int d = 0; d < 7; d++) max += (d ? "." : "") + tag;
  pruefe(max.size() == 173 && hz::vorlage_lesen(max, t) && t[6].size() == 59, "größte Vorlage: 173 Zeichen, Tag passt in 60");
  pruefe(hz::vorlage_lesen("Leer|......", t), "Plan ohne Wechsel ist gültig");
  for (const char *s : {"", "Name", "|......", "N|.....", "N|.......", "N|AB......", "N|A B......", "N|___......"})
    pruefe(!hz::vorlage_lesen(s, t), (std::string("ungültig: „") + s + "“").c_str());
  pruefe(!hz::vorlage_lesen("N|" + z(60, 1) + "......", t) && !hz::vorlage_lesen("N|" + z(60, 15) + "......", t), "Halbstufen 1 und 15 ungültig");
  pruefe(!hz::vorlage_lesen("N|" + tag + z(1, 2) + "......", t), "7 Wechsel an einem Tag ungültig");

  for (auto &x : tage_) x.state = "06:00=5 22:30=1";
  plan_laden.execute();
  vorlage_2.state = "Ferien|" + z(480, 9) + z(1020, 0) + "." + z(360, 10) + z(1350, 2) + ".....";
  gerechnet = geschrieben = 0;
  vorlage_laden(2);
  pruefe(tage_[0].state == "08:00=4.5 17:00=M" && tage_[2].state.empty(), "Laden setzt den Wochenplan");
  pruefe(gerechnet == 1 && !plan_sperre, "nur einmal neu gerechnet, Sperre wieder aus");
  pruefe(geschrieben == 6, "gleicher Tag (Di) wird nicht geschrieben");
  pruefe(hz::stufe_um(0, 500) == 9 && hz::plan_manuell_um(0, 1100), "Plan gilt sofort");
  vorlage_laden(2);
  pruefe(geschrieben == 6, "nochmal laden schreibt nichts");
  gerechnet = 0;
  vorlage_laden(0); vorlage_laden(3); vorlage_laden(6);
  pruefe(geschrieben == 6 && gerechnet == 0, "0, freier Platz und 6 ändern nichts");
  printf("\n%d Prüfungen, %d Fehler\n", pruef, fehler);
  return fehler != 0;
}
