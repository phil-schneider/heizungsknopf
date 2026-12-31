// Test für den änderbaren Login (ab 1.14.0): hz::login_lesen und das Lambda login_setzen aus heizung.yaml.
// Aufruf in firmware/test:  python3 modus_extract.py && g++ -std=c++17 -o login_test login_test.cpp && ./login_test
#include "../heizung_logik.h"
#include <map>
#include <vector>
using std::string;
#define id(x) x
#define ESP_LOGW(...)
#define ESP_LOGI(...)
static std::map<uint32_t, std::vector<uint8_t>> NVS;           // überlebt den simulierten Neustart
struct ESPPreferenceObject {
  uint32_t k = 0;
  template<class T> bool save(const T *v) { NVS[k].assign((const uint8_t *) v, (const uint8_t *) v + sizeof(T)); return true; }
  template<class T> bool load(T *v) { auto i = NVS.find(k); if (i == NVS.end() || i->second.size() != sizeof(T)) return false; memcpy(v, i->second.data(), sizeof(T)); return true; }
};
struct Prefs { template<class T> ESPPreferenceObject make_preference(uint32_t k) { return {k}; } bool sync() { return true; } } prefs, *global_preferences = &prefs;
static uint32_t fnv1_hash(const char *s) { uint32_t h = 2166136261u; while (*s) { h *= 16777619u; h ^= (uint8_t) *s++; } return h; }
namespace web_server_base { struct B { const char *u, *p; void set_auth_username(const char *x) { u = x; } void set_auth_password(const char *x) { p = x; } } b, *global_web_server_base = &b; }
static int login_status = 0;
template<int N> void lauf(string neu) {        // N = Startnummer: eigene static-Variablen je Neustart
#include "login_setzen.inc"
}
static int gut = 0, schlecht = 0;
static void ist(const char *t, bool ok) { ok ? gut++ : schlecht++; if (!ok) printf("FEHLER %s\n", t); }
static void start() { web_server_base::b = {"admin", "aus-secrets"}; login_status = -1; }
static bool gilt(const char *u, const char *p) { return !strcmp(web_server_base::b.u, u) && !strcmp(web_server_base::b.p, p); }
int main() {
  hz::Login l;
  ist("normal", hz::login_lesen("philipp:geheim99", l) && !strcmp(l.user, "philipp") && !strcmp(l.pw, "geheim99"));
  ist("Doppelpunkt im Passwort", hz::login_lesen("a:b:c:d:e:f", l) && !strcmp(l.pw, "b:c:d:e:f"));
  ist("Leerzeichen im Passwort", hz::login_lesen("a:ein langer Satz", l));
  ist("zu kurz", !hz::login_lesen("a:1234567", l));
  ist("ohne Doppelpunkt", !hz::login_lesen("nurpasswort", l));
  ist("ohne Benutzer", !hz::login_lesen(":12345678", l));
  ist("Leerzeichen im Benutzer", !hz::login_lesen("a b:12345678", l));
  ist("Anführungszeichen im Benutzer", !hz::login_lesen("a\"b:12345678", l));
  ist("Umlaut", !hz::login_lesen("a:pässwört1", l));
  ist("32/64 Zeichen", hz::login_lesen(string(32, 'u') + ":" + string(64, 'p'), l));
  ist("33 Zeichen Benutzer", !hz::login_lesen(string(33, 'u') + ":12345678", l));
  ist("65 Zeichen Passwort", !hz::login_lesen("u:" + string(65, 'p'), l));

  start(); lauf<1>("");
  ist("erster Start: Login aus der Firmware", gilt("admin", "aus-secrets") && login_status == WERK_SOLL);
  lauf<1>("philipp:kurz");
  ist("ungültig ändert nichts", gilt("admin", "aus-secrets") && login_status == WERK_SOLL);
  lauf<1>("philipp:geheim99");
  ist("geändert", gilt("philipp", "geheim99") && login_status == 1);
  lauf<1>("philipp:nochmal99");
  ist("nochmals geändert", gilt("philipp", "nochmal99"));
  lauf<1>("x:kurz");
  ist("ungültig danach: alter Login bleibt", gilt("philipp", "nochmal99") && login_status == 1);
  start(); lauf<2>("");
  ist("nach Neustart noch da", gilt("philipp", "nochmal99") && login_status == 1);
  lauf<2>("-");
  start(); lauf<3>("");
  ist("zurückgesetzt nach Neustart", gilt("admin", "aus-secrets") && login_status == WERK_SOLL);
  lauf<3>("neu:geheim100"); start(); lauf<4>("");
  ist("nach dem Zurücksetzen wieder änderbar", gilt("neu", "geheim100"));
  printf("%d ok, %d Fehler\n", gut, schlecht);
  return schlecht != 0;
}
