// Heizungs-Knopf – reine Logik (Wochenplan, Datum/Zeit-Helfer, TMC2209-Datagramme, Winkelsensor AS5600, Verlauf)
// Wird von heizung.yaml eingebunden. Keine ESPHome-Abhängigkeiten, damit testbar.
#pragma once
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <ctime>
#include <string>
#if defined(ESP_PLATFORM)
#include <esp_system.h>   // esp_reset_reason()
#endif

namespace hz {

static const int MAX_WECHSEL = 6;
static const int STUFE_MIN = 1;   // ab 1.1.1: kleinste Stufe 1, ✱ wird nicht mehr angefahren
// Ab 1.4.0 gibt es halbe Stufen. Intern zählt die Firmware in Halbstufen (hs = Stufe × 2):
// Stufe 1 = 2, Stufe 3½ = 7, Stufe 7 = 14.
static const int HS_MIN = 2 * STUFE_MIN;
static const int HS_MAX = 14;
inline int hs_begrenzen(int hs) { return hs < HS_MIN ? HS_MIN : (hs > HS_MAX ? HS_MAX : hs); }
inline int hs_aus_stufe(float stufe) { return hs_begrenzen((int) lroundf(stufe * 2.0f)); }
// Text für Anzeige und Web: 7 -> "3,5" (komma) bzw. "3.5", 6 -> "3"
inline std::string hs_text(int hs, bool komma = true) {
  char b[16];
  if (hs % 2) snprintf(b, sizeof(b), "%d%c5", hs / 2, komma ? ',' : '.');
  else snprintf(b, sizeof(b), "%d", hs / 2);
  return std::string(b);
}
// Ab 1.14.0: Login der Weboberfläche. Eingabe „Benutzer:Passwort“, nur druckbares ASCII, weil der Browser
// den Benutzer in Anführungszeichen schickt und Umlaute je nach Browser verschieden kodiert.
struct Login {
  char user[33];
  char pw[65];
};
static const size_t LOGIN_PW_MIN = 8;
inline bool login_gueltig(const Login &l) {
  if (memchr(l.user, 0, sizeof(l.user)) == nullptr || memchr(l.pw, 0, sizeof(l.pw)) == nullptr) return false;
  if (l.user[0] == 0 || strlen(l.pw) < LOGIN_PW_MIN) return false;
  for (const char *c = l.user; *c; c++)
    if (*c <= 0x20 || *c >= 0x7f || *c == ':' || *c == '"' || *c == '\\' || *c == ',') return false;
  for (const char *c = l.pw; *c; c++)
    if (*c < 0x20 || *c >= 0x7f) return false;
  return true;
}
inline bool login_lesen(const std::string &t, Login &l) {
  l = Login{};
  const size_t p = t.find(':');
  if (p == std::string::npos || p >= sizeof(l.user) || t.size() - p - 1 >= sizeof(l.pw)) return false;
  if (t.find('\0') != std::string::npos) return false;
  memcpy(l.user, t.data(), p);
  memcpy(l.pw, t.data() + p + 1, t.size() - p - 1);
  return login_gueltig(l);
}
static const char *const WT[7] = {"Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"};

// Ab 1.10.0: Ein Planeintrag kann statt einer Stufe „Manuell“ sein (Text „17:00=M“). Ab dieser Zeit
// verstellt der Plan nichts: Die Stufe bleibt, wie sie ist, und was man von Hand wählt, gilt bis zum
// nächsten Eintrag mit Stufe. Intern Wert PLAN_MANUELL statt einer Halbstufe.
static const int PLAN_MANUELL = 0;
// Planeintrag als Text: Halbstufe -> "5" / "5,5", PLAN_MANUELL -> "Manuell"
inline std::string plan_text(int hs, bool komma = true) {
  return hs == PLAN_MANUELL ? std::string("Manuell") : hs_text(hs, komma);
}

struct Wechsel {
  int16_t minute;  // Minuten seit Mitternacht
  int8_t stufe;    // Halbstufen 2 … 14 (ab 1.4.0), ab 1.10.0 auch PLAN_MANUELL
};
struct Tag {
  Wechsel w[MAX_WECHSEL];
  uint8_t n;
};
static Tag plan[7];  // 0 = Montag … 6 = Sonntag

// ESPHome: day_of_week 1 = Sonntag … 7 = Samstag  ->  0 = Montag … 6 = Sonntag
inline int wtag_mo0(int dow_esphome) { return (dow_esphome + 5) % 7; }

// Text "06:00=5 08:30=2 17:00=5.5 22:30=1" einlesen (max. 6 Einträge, wird sortiert).
// Halbe Stufen mit Punkt (".5"); das Komma trennt hier Einträge. Ab 1.10.0 "17:00=M" = Manuell.
inline void parse_tag(int tag, const std::string &s) {
  if (tag < 0 || tag > 6) return;
  Tag &t = plan[tag];
  t.n = 0;
  const char *p = s.c_str();
  while (*p && t.n < MAX_WECHSEL) {
    while (*p == ' ' || *p == ',' || *p == ';') p++;
    if (!*p) break;
    int h = -1, m = -1, l = -1, used = 0, used_m = 0;
    bool gut = false;
    if (sscanf(p, "%d:%d=%n", &h, &m, &used_m) == 2 && used_m > 0 && (p[used_m] == 'M' || p[used_m] == 'm') &&
        h >= 0 && h <= 23 && m >= 0 && m <= 59) {
      l = PLAN_MANUELL;                                    // ab 1.10.0: "17:00=M"
      gut = true;
    } else if (sscanf(p, "%d:%d=%d%n", &h, &m, &l, &used) == 3 && h >= 0 && h <= 23 && m >= 0 && m <= 59 &&
               l >= 0 && l <= 7) {
      l *= 2;                                              // in Halbstufen
      if (p[used] == '.' && p[used + 1] == '5') l += 1;    // "3.5" = Stufe 3½
      l = hs_begrenzen(l);   // ab 1.1.1 gibt es kein ✱ mehr: alte Einträge "=0" gelten als 1
      gut = true;
    }
    if (gut) {
      int16_t minute = (int16_t) (h * 60 + m);
      bool doppelt = false;
      for (int i = 0; i < t.n; i++)
        if (t.w[i].minute == minute) {
          t.w[i].stufe = (int8_t) l;
          doppelt = true;
        }
      if (!doppelt) {
        t.w[t.n].minute = minute;
        t.w[t.n].stufe = (int8_t) l;
        t.n++;
      }
    }
    while (*p && *p != ' ' && *p != ',' && *p != ';') p++;  // zum nächsten Eintrag
  }
  for (int i = 1; i < t.n; i++) {  // Einfügesortierung
    Wechsel x = t.w[i];
    int j = i - 1;
    while (j >= 0 && t.w[j].minute > x.minute) {
      t.w[j + 1] = t.w[j];
      j--;
    }
    t.w[j + 1] = x;
  }
}

// ---------- Planvorlagen (ab 1.12.0) ----------
// Eine Vorlage ist ein ganzer Wochenplan mit Namen in einem Text: "Name|Mo.Di.Mi.Do.Fr.Sa.So".
// Je Wechsel 3 Zeichen (Alphabet A–Z a–z 0–9 - _, höchstwertiges zuerst): Minute × 16 + Halbstufe
// (2 … 14, 0 = „Manuell“). Höchstens 40 Byte Name + 1 + 7 × 18 + 6 = 173 Zeichen. Leer = Platz frei.
// Schreiben macht die Weboberfläche (vlCode in heizung_ui.js), hier wird nur gelesen.
// Füllt tage[] mit Texten wie in „Plan Mo“ … „Plan So“; false = leer oder ungültig (tage unbrauchbar).
inline bool vorlage_lesen(const std::string &s, std::string tage[7]) {
  const size_t p = s.find('|');
  if (p == std::string::npos || p == 0) return false;
  int tag = 0, n = 0;
  for (int d = 0; d < 7; d++) tage[d].clear();
  size_t i = p + 1;
  while (i < s.size()) {
    if (s[i] == '.') {
      if (++tag > 6) return false;
      n = 0;
      i++;
      continue;
    }
    if (i + 3 > s.size() || ++n > MAX_WECHSEL) return false;
    int w = 0;
    for (int k = 0; k < 3; k++) {
      const char c = s[i + k];
      int v;
      if (c >= 'A' && c <= 'Z') v = c - 'A';
      else if (c >= 'a' && c <= 'z') v = c - 'a' + 26;
      else if (c >= '0' && c <= '9') v = c - '0' + 52;
      else if (c == '-') v = 62;
      else if (c == '_') v = 63;
      else return false;
      w = w * 64 + v;
    }
    const int minute = w >> 4, hs = w & 15;
    if (minute >= 1440 || (hs != PLAN_MANUELL && (hs < HS_MIN || hs > HS_MAX))) return false;
    char b[24];
    snprintf(b, sizeof(b), "%s%02d:%02d=", tage[tag].empty() ? "" : " ", minute / 60, minute % 60);
    tage[tag] += b;
    tage[tag] += hs == PLAN_MANUELL ? std::string("M") : hs_text(hs, false);
    i += 3;
  }
  return tag == 6;
}

inline bool hat_plan() {
  for (int d = 0; d < 7; d++)
    if (plan[d].n > 0) return true;
  return false;
}

// Welche Stufe gilt laut Plan jetzt? In Halbstufen, -1 = kein Plan vorhanden,
// PLAN_MANUELL = Abschnitt „Manuell“ (ab 1.10.0: Stufe nicht verstellen)
inline int stufe_um(int tag, int minute) {
  for (int back = 0; back <= 7; back++) {
    int d = ((tag - back) % 7 + 7) % 7;
    const Tag &t = plan[d];
    for (int i = t.n - 1; i >= 0; i--)
      if (back > 0 || t.w[i].minute <= minute) return t.w[i].stufe;
  }
  return -1;
}

// Ab 1.10.0: Gilt laut Plan gerade ein Abschnitt „Manuell“?
inline bool plan_manuell_um(int tag, int minute) { return stufe_um(tag, minute) == PLAN_MANUELL; }

// Ist genau jetzt ein Wechsel fällig?
inline bool wechsel_bei(int tag, int minute) {
  const Tag &t = plan[((tag % 7) + 7) % 7];
  for (int i = 0; i < t.n; i++)
    if (t.w[i].minute == minute) return true;
  return false;
}

// Nächster Wechsel nach "jetzt" (n_stufe in Halbstufen oder PLAN_MANUELL). tage_voraus: 0 = heute, 1 = morgen, …
inline bool naechster(int tag, int minute, int &n_tag, int &n_minute, int &n_stufe, int &tage_voraus) {
  for (int vor = 0; vor <= 7; vor++) {
    int d = (tag + vor) % 7;
    const Tag &t = plan[d];
    for (int i = 0; i < t.n; i++)
      if (vor > 0 || t.w[i].minute > minute) {
        n_tag = d;
        n_minute = t.w[i].minute;
        n_stufe = t.w[i].stufe;
        tage_voraus = vor;
        return true;
      }
  }
  return false;
}

// Urlaubsende: heute + tage, um hh:mm Ortszeit (berücksichtigt Sommer-/Winterzeit)
inline uint32_t urlaub_ende(time_t jetzt, int tage, int hh, int mm) {
  struct tm tmv;
  localtime_r(&jetzt, &tmv);
  tmv.tm_mday += tage;
  tmv.tm_hour = hh;
  tmv.tm_min = mm;
  tmv.tm_sec = 0;
  tmv.tm_isdst = -1;
  return (uint32_t) mktime(&tmv);
}

// Anzahl Kalendertage von jetzt bis ende (0 = heute)
inline int tage_bis(time_t jetzt, time_t ende) {
  if (ende <= jetzt) return 0;
  struct tm a, b;
  localtime_r(&jetzt, &a);
  localtime_r(&ende, &b);
  a.tm_hour = 12; a.tm_min = 0; a.tm_sec = 0; a.tm_isdst = -1;
  b.tm_hour = 12; b.tm_min = 0; b.tm_sec = 0; b.tm_isdst = -1;
  double diff = difftime(mktime(&b), mktime(&a));
  return (int) ((diff + 43200) / 86400);
}

// "Sa 22.11." bzw. "22.11."
inline std::string fmt_datum(time_t t, bool mit_wtag) {
  struct tm v;
  localtime_r(&t, &v);
  char b[20];
  if (mit_wtag)
    snprintf(b, sizeof(b), "%s %02d.%02d.", WT[(v.tm_wday + 6) % 7], v.tm_mday, v.tm_mon + 1);
  else
    snprintf(b, sizeof(b), "%02d.%02d.", v.tm_mday, v.tm_mon + 1);
  return std::string(b);
}

// "23:05"
inline std::string fmt_zeit(time_t t) {
  struct tm v;
  localtime_r(&t, &v);
  char b[8];
  snprintf(b, sizeof(b), "%02d:%02d", v.tm_hour, v.tm_min);
  return std::string(b);
}

// Liegt die Minute des Tages (0 … 1439) im Zeitfenster [von, bis)?
// Das Fenster darf über Mitternacht gehen (z. B. 22:00 – 06:00). von == bis heisst: ganzer Tag.
inline bool im_zeitfenster(int minute, int von, int bis) {
  if (von == bis) return true;
  if (von < bis) return minute >= von && minute < bis;
  return minute >= von || minute < bis;
}

// Ab 1.5.0: Abstand in Minuten vom Zeitpunkt (Tag 0 = Mo, Minute des Tages) zum nächstgelegenen
// Wechsel im Wochenplan, davor oder danach. Schaut auch in den Vortag und den Folgetag
// (Wechsel um 00:05 ist von 23:58 aus 7 Minuten entfernt). -1 = Plan leer.
inline int minuten_zum_wechsel(int tag, int minute) {
  int best = -1;
  for (int dv = -1; dv <= 1; dv++) {
    const Tag &t = plan[((tag + dv) % 7 + 7) % 7];
    for (int i = 0; i < t.n; i++) {
      const int d = std::abs(t.w[i].minute + dv * 1440 - minute);
      if (best < 0 || d < best) best = d;
    }
  }
  return best;
}

// Liegt ein Planwechsel höchstens fenster Minuten vor oder nach jetzt? fenster <= 0: nie.
inline bool wechsel_nahe(int tag, int minute, int fenster) {
  if (fenster <= 0) return false;
  const int d = minuten_zum_wechsel(tag, minute);
  return d >= 0 && d <= fenster;
}

// ---------------------------------------------------------------------
// OLED SSD1306/SSD1309: Helligkeit. Das Kontrast-Register (0x81) allein dimmt kaum sichtbar.
// Deutlich dunkler wird es erst mit kürzerer Vorladezeit der Pixel (Befehl 0xD9):
// Wert = (Phase 2 << 4) | Phase 1, je 1 … 15 Takte. ESPHome setzt beim Start 0xF1 (hell).
// ---------------------------------------------------------------------
static const uint8_t OLED_VORLADUNG_HELL = 0xF1;

// Einstellung „Vorladung gedimmt“ 1 … 15 (Phase 2) -> Registerwert, Phase 1 = 1 Takt.
// 15 ergibt 0xF1, also wie hell; kleiner = dunkler.
inline uint8_t oled_vorladung(int phase2) {
  if (phase2 < 1) phase2 = 1;
  if (phase2 > 15) phase2 = 15;
  return (uint8_t) ((phase2 << 4) | 0x01);
}

// Vorladung und Kontrast setzen. d = das I2C-Display aus ESPHome; in Lambdas ist id(oled)
// ein Zeiger. Befehle gehen mit Steuerbyte 0x00 wie in der ESPHome-Komponente selbst.
template <typename D> inline void oled_helligkeit(D *d, uint8_t vorladung, float kontrast) {
  d->write_byte(0x00, 0xD9);
  d->write_byte(0x00, vorladung);
  d->set_contrast(kontrast);
}

// ---------------------------------------------------------------------
// TMC2209 Eindraht-UART (Datenblatt Kap. 4). Adresse 0, weil MS1 = MS2 = GND.
// ---------------------------------------------------------------------
static const uint8_t TMC_ADR = 0;
static const uint8_t TMC_GCONF = 0x00;
static const uint8_t TMC_IFCNT = 0x02;        // zählt erfolgreiche Schreibzugriffe (8 Bit)
static const uint8_t TMC_IHOLD_IRUN = 0x10;
// GCONF ab 1.1.1:
//   Bit 0 I_scale_analog = 0 -> Strom aus interner Referenz, VREF/R9 wird ignoriert.
//         Damit ist der Strom nur noch per UART eingestellt (bis ca. 1,64 A eff.).
//         Antwortet der Treiber nicht, bleibt er beim Einschaltwert (VREF, ca. 0,7 A).
//   Bit 2 en_SpreadCycle = 1 -> SpreadCycle (mehr Kraft, leises Summen), 0 -> StealthChop.
//   Bit 6 pdn_disable = 1 (UART statt PDN), Bit 7 mstep_reg_select = 0 (1/8 über MS1/MS2),
//   Bit 8 multistep_filt = 1.
inline uint32_t tmc_gconf(bool spreadcycle) { return 0x00000140u | (spreadcycle ? 0x4u : 0u); }

// Sense-Widerstände R10/R11 = 0,12 Ohm (+ 0,02 Ohm intern), vsense = 0 (Vfs = 0,325 V):
// I_eff = (CS + 1) / 32 * 0,325 V / 0,14 Ohm / Wurzel 2  ->  CS = 31 ergibt ca. 1641 mA.
static const int TMC_MA_MAX = 1641;
static const int TMC_MA_GRENZE = 1400;   // mehr lassen wir nicht zu (Treiber ohne Kühlkörper)

inline int tmc_cs_aus_ma(int ma) {
  if (ma > TMC_MA_GRENZE) ma = TMC_MA_GRENZE;
  int cs = (ma * 32 + TMC_MA_MAX / 2) / TMC_MA_MAX - 1;
  if (cs < 0) cs = 0;
  if (cs > 31) cs = 31;
  return cs;
}
inline int tmc_ma_aus_cs(int cs) { return (cs + 1) * TMC_MA_MAX / 32; }

// Strom in mA -> Registerwert IHOLD_IRUN (IHOLD = halber Fahrstrom, IHOLDDELAY = 4).
// Im Stillstand ist der Treiber ohnehin über ENN abgeschaltet.
inline uint32_t tmc_ihold_irun_ma(int ma) {
  const int irun = tmc_cs_aus_ma(ma);
  const int ihold = irun / 2;
  return (uint32_t) ihold | ((uint32_t) irun << 8) | (4u << 16);
}

// ---------------------------------------------------------------------
// Mechanik ab 1.1.1: Nullpunkt = Anschlag 7, gezählt in Schritten Richtung 1.
// Stufe 7 liegt pos7 Schritte vor dem Anschlag, jede Stufe darunter je_stufe weiter.
// ---------------------------------------------------------------------
// Ab 1.4.0 in Halbstufen (hs 2 … 14): eine Halbstufe ist je_stufe / 2 Schritte.
inline int schritte_fuer_stufe(int hs, int pos7, int je_stufe, int grenze) {
  hs = hs_begrenzen(hs);
  int t = pos7 + ((HS_MAX - hs) * je_stufe + 1) / 2;
  if (t > grenze) t = grenze;
  if (t < 0) t = 0;
  return t;
}

// Umkehrung (ab 1.3.0, für die Handbedienung): nächstliegende Stufe zu einer Position,
// ab 1.4.0 als Halbstufe. Hinter Stufe 7 (Richtung Anschlag) gilt 7, hinter Stufe 1 (Richtung ✱) gilt 1.
inline int stufe_aus_position(int pos, int pos7, int je_stufe) {
  if (je_stufe <= 0) return HS_MAX;
  return hs_begrenzen(HS_MAX - (int) lroundf(2.0f * (float) (pos - pos7) / (float) je_stufe));
}

// ---------------------------------------------------------------------
// Winkelsensor AS5600 (ab 1.3.0, optional) – Magnet auf der Motorwelle.
// 4096 Zähler pro Motorumdrehung, Motor 200 Vollschritte × 1/8 = 1600 Schritte pro Umdrehung
//   -> 2,56 Zähler pro Schritt. ✱ → 7 sind ca. 1,27 Motorumdrehungen, der Sensor allein ist also
//   mehrdeutig; die Firmware zählt die Umdrehungen mit (fortlaufende Summe as_summe).
// Position in Schritten ab Anschlag 7 (Richtung 1 positiv): pos = dir * (summe - null) / 2,56.
//   null = Sensorsumme am Anschlag 7 (bei der Referenzfahrt gemessen),
//   dir  = +1 / -1 je nachdem, wie herum Chip und Magnet sitzen (wird selbst gelernt).
// ---------------------------------------------------------------------
static const uint8_t AS_ADR = 0x36;
static const uint8_t AS_REG_STATUS = 0x0B;      // Bit 5 MD Magnet erkannt, Bit 4 ML zu schwach, Bit 3 MH zu stark
static const uint8_t AS_REG_RAW = 0x0C;         // RAW ANGLE, 12 Bit, 2 Byte
static const uint8_t AS_REG_AGC = 0x1A;
static const float AS_PRO_SCHRITT = 4096.0f / 1600.0f;   // 2,56

// Status-Codes in der Firmware
static const int AS_UNGEPRUEFT = -1;
static const int AS_FEHLT = 0;        // keine Antwort am I2C-Bus (Sensor nicht angeschlossen)
static const int AS_OK = 1;
static const int AS_KEIN_MAGNET = 2;
static const int AS_SCHWACH = 3;      // Magnet zu weit weg, Werte trotzdem brauchbar
static const int AS_STARK = 4;        // Magnet zu nah, Werte trotzdem brauchbar

inline int as_status_aus_reg(uint8_t st) {
  if (!(st & 0x20)) return AS_KEIN_MAGNET;
  if (st & 0x10) return AS_SCHWACH;
  if (st & 0x08) return AS_STARK;
  return AS_OK;
}
inline bool as_nutzbar(int status) { return status == AS_OK || status == AS_SCHWACH || status == AS_STARK; }

inline const char *as_status_text(int status) {
  switch (status) {
    case AS_UNGEPRUEFT: return "-";
    case AS_FEHLT: return "nicht gefunden";
    case AS_OK: return "ok";
    case AS_KEIN_MAGNET: return "kein Magnet";
    case AS_SCHWACH: return "Magnet schwach";
    case AS_STARK: return "Magnet zu nah";
    default: return "?";
  }
}

// Differenz zweier Rohwerte (0 … 4095) auf -2048 … 2047 bringen (Überlauf bei 0/4095)
inline int as_wrap(int d) {
  d %= 4096;
  if (d > 2047) d -= 4096;
  if (d < -2048) d += 4096;
  return d;
}

// Position in Schritten ab Anschlag 7 aus der fortlaufenden Sensorsumme
inline int as_pos(int32_t summe, int32_t null, int dir) {
  return (int) lroundf((float) (dir >= 0 ? 1 : -1) * (float) (summe - null) / AS_PRO_SCHRITT);
}

// Nach einem Neustart kennt der Sensor nur den Winkel innerhalb einer Motorumdrehung.
// Wählt die Umdrehung so, dass die Position am nächsten bei p_ref liegt (zuletzt gespeicherte
// Position). Ergebnis: fortlaufende Summe passend zu null/dir.
inline int32_t as_rahmen(int raw, int32_t null, int dir, int p_ref) {
  const float erwartet = (float) null + (float) (dir >= 0 ? 1 : -1) * (float) p_ref * AS_PRO_SCHRITT;
  const int32_t k = (int32_t) lroundf((erwartet - (float) raw) / 4096.0f);
  return (int32_t) raw + 4096 * k;
}

// ---------------------------------------------------------------------
// CRC8 nach Datenblatt (Polynom x^8 + x^2 + x + 1, Bits LSB zuerst)
inline uint8_t tmc_crc(const uint8_t *d, int n) {
  uint8_t crc = 0;
  for (int i = 0; i < n; i++) {
    uint8_t b = d[i];
    for (int j = 0; j < 8; j++) {
      if (((crc >> 7) ^ (b & 0x01)) != 0) crc = (uint8_t) ((crc << 1) ^ 0x07);
      else crc = (uint8_t) (crc << 1);
      b >>= 1;
    }
  }
  return crc;
}

// Schreibzugriff: 8 Byte
inline void tmc_schreibdatagramm(uint8_t out[8], uint8_t reg, uint32_t wert) {
  out[0] = 0x05;
  out[1] = TMC_ADR;
  out[2] = (uint8_t) (reg | 0x80);
  out[3] = (uint8_t) (wert >> 24);
  out[4] = (uint8_t) (wert >> 16);
  out[5] = (uint8_t) (wert >> 8);
  out[6] = (uint8_t) wert;
  out[7] = tmc_crc(out, 7);
}

// Leseanfrage: 4 Byte
inline void tmc_leseanfrage(uint8_t out[4], uint8_t reg) {
  out[0] = 0x05;
  out[1] = TMC_ADR;
  out[2] = (uint8_t) (reg & 0x7F);
  out[3] = tmc_crc(out, 3);
}

// Antwort (8 Byte: 05 FF reg d3 d2 d1 d0 crc) prüfen und Wert auslesen
inline bool tmc_antwort(const uint8_t in[8], uint8_t reg, uint32_t &wert) {
  if (in[0] != 0x05 || in[1] != 0xFF || in[2] != (reg & 0x7F)) return false;
  if (tmc_crc(in, 7) != in[7]) return false;
  wert = ((uint32_t) in[3] << 24) | ((uint32_t) in[4] << 16) | ((uint32_t) in[5] << 8) | in[6];
  return true;
}

// ---------------------------------------------------------------------
// Info-Seiten im Menü
// ---------------------------------------------------------------------

// Build-Zeit aus __DATE__ ("Nov 30 2026") und __TIME__ ("19:20:05") -> "30.11.26 19:20"
inline std::string fmt_build(const char *datum, const char *zeit) {
  static const char *const MON[12] = {"Jan", "Feb", "Mar", "Apr", "May", "Jun",
                                      "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"};
  char m[4] = {0};
  int tag = 0, jahr = 0, hh = 0, mm = 0;
  if (sscanf(datum, "%3s %d %d", m, &tag, &jahr) != 3) return std::string(datum);
  int mon = 0;
  for (int i = 0; i < 12; i++)
    if (strcmp(m, MON[i]) == 0) mon = i + 1;
  sscanf(zeit, "%d:%d", &hh, &mm);
  char b[20];
  snprintf(b, sizeof(b), "%02d.%02d.%02d %02d:%02d", tag, mon, jahr % 100, hh, mm);
  return std::string(b);
}

// Laufzeit in Sekunden -> "3 T 04:12" bzw. "04:12 h" (Stunden:Minuten)
inline std::string fmt_laufzeit(uint32_t sek) {
  const uint32_t t = sek / 86400, h = (sek / 3600) % 24, m = (sek / 60) % 60;
  char b[24];
  if (t > 0) snprintf(b, sizeof(b), "%u T %02u:%02u", (unsigned) t, (unsigned) h, (unsigned) m);
  else snprintf(b, sizeof(b), "%02u:%02u h", (unsigned) h, (unsigned) m);
  return std::string(b);
}

// Grund des letzten Neustarts (Werte von esp_reset_reason_t aus ESP-IDF)
inline const char *neustart_text(int grund) {
  switch (grund) {
    case 1: return "Strom ein";
    case 2: return "Reset-Taste";
    case 3: return "Neustart/Update";
    case 4: return "Absturz";
    case 5: case 6: case 7: return "Watchdog";
    case 8: return "Deep Sleep";
    case 9: case 14: return "Unterspannung";
    case 11: case 12: return "USB/JTAG";
    default: return "unbekannt";
  }
}
inline const char *neustart_grund() {
#if defined(ESP_PLATFORM)
  return neustart_text((int) esp_reset_reason());
#else
  return neustart_text(0);
#endif
}


// ---------- Verlauf (ab 1.7.0) ----------
// 14 Tage: je Stunde Ø Raumtemperatur und Brennerminuten, dazu jeder Stufenwechsel mit Uhrzeit.
// VerlaufStd und VerlaufEv liegen im NVS (ab 1.8.0 als statische Variablen im Minutentakt von heizung.yaml
// mit eigenem Preference-Schlüssel, vorher als globals). Sie ändern sich nur einmal pro Stunde bzw. bei
// einem Stufenwechsel; ESPHome schreibt dann spätestens nach flash_write_interval (60 s) und beim
// geordneten Neustart (Update). Verloren geht höchstens die laufende Stunde.
static const int VL_STD = 14 * 24;                 // Stunden im Ring
static const int VL_EV = 200;                      // Stufenwechsel (ca. 14 pro Tag)
static const int16_t VL_LEER = -32768;             // keine Temperatur in dieser Stunde
static const uint8_t VL_BLEER = 255;               // keine Brennerminuten (Gerät war aus)
static const uint32_t VL_EPOCH_MIN = 1735689600u / 60;   // 01.01.2025 in Unix-Minuten

struct VerlaufStd {
  uint32_t letzte;            // Stundennummer (Unix-Zeit / 3600) des neuesten Eintrags, 0 = leer
  int16_t temp[VL_STD];       // Ø Temperatur × 10, Index = Stunde % VL_STD
  uint8_t bren[VL_STD];       // Minuten mit Brenner an
};
struct VerlaufEv {
  uint16_t n;
  uint16_t frei;
  uint32_t e[VL_EV];          // (Minuten seit VL_EPOCH_MIN) << 4 | Halbstufe, ältester zuerst
};
struct VerlaufAkku {          // laufende Stunde, nur im RAM
  uint32_t stunde;
  float summe;
  uint16_t n_temp, n_min, bren_min;
};

inline void vl_ablegen(VerlaufStd &v, uint32_t stunde, int16_t t10, uint8_t bmin) {
  if (stunde == 0) return;
  if (v.letzte != 0 && stunde < v.letzte) return;                  // Uhr zurückgesprungen: ignorieren
  if (v.letzte == 0 || stunde >= v.letzte + VL_STD) {             // leer oder alles zu alt
    for (int i = 0; i < VL_STD; i++) { v.temp[i] = VL_LEER; v.bren[i] = VL_BLEER; }
  } else {
    for (uint32_t s = v.letzte + 1; s < stunde; s++) { v.temp[s % VL_STD] = VL_LEER; v.bren[s % VL_STD] = VL_BLEER; }
  }
  v.temp[stunde % VL_STD] = t10;
  v.bren[stunde % VL_STD] = bmin;
  v.letzte = stunde;
}

// Jede Minute aufrufen. Gibt true zurück, wenn eine Stunde abgeschlossen und abgelegt wurde.
inline bool vl_minute(VerlaufStd &v, VerlaufAkku &a, uint32_t jetzt, float temp, bool temp_ok, bool brenner) {
  const uint32_t stunde = jetzt / 3600;
  bool neu = false;
  if (a.stunde != stunde) {
    if (a.stunde != 0 && a.n_min > 0) {
      const int16_t t10 = a.n_temp ? (int16_t) lroundf(a.summe / a.n_temp * 10.0f) : VL_LEER;
      vl_ablegen(v, a.stunde, t10, (uint8_t) (a.bren_min > 60 ? 60 : a.bren_min));
      neu = true;
    }
    a = VerlaufAkku{};
    a.stunde = stunde;
  }
  a.n_min++;
  if (temp_ok && !std::isnan(temp)) { a.summe += temp; a.n_temp++; }
  if (brenner) a.bren_min++;
  return neu;
}

inline void vl_ev_weg(VerlaufEv &v) {               // ältesten Eintrag entfernen
  if (!v.n) return;
  memmove(v.e, v.e + 1, (v.n - 1) * sizeof(uint32_t));
  v.n--;
}
// Stufe merken, wenn sie sich geändert hat. true = neuer Eintrag.
inline bool vl_stufe(VerlaufEv &v, uint32_t jetzt, int hs) {
  if (v.n > VL_EV) v.n = 0;                                      // unbrauchbare Daten
  const uint32_t jetzt_min = jetzt / 60;
  if (jetzt_min < VL_EPOCH_MIN) return false;
  const uint32_t m = jetzt_min - VL_EPOCH_MIN;
  hs &= 15;
  if (v.n && (int) (v.e[v.n - 1] & 15) == hs) return false;
  if (v.n && (v.e[v.n - 1] >> 4) == m) {                         // in derselben Minute: ersetzen
    v.e[v.n - 1] = (m << 4) | hs;
    if (v.n >= 2 && (int) (v.e[v.n - 2] & 15) == hs) v.n--;      // war nur ein kurzes Hin und Her
    return true;
  }
  // älter als 14 Tage weg; der letzte Eintrag davor bleibt (Stufe am Anfang des Fensters)
  const uint32_t grenze = m > (uint32_t) VL_STD * 60 ? m - (uint32_t) VL_STD * 60 : 0;
  while (v.n >= 2 && (v.e[1] >> 4) <= grenze) vl_ev_weg(v);
  if (v.n >= VL_EV) vl_ev_weg(v);
  v.e[v.n++] = (m << 4) | hs;
  return true;
}

// Text für die Weboberfläche, kompakt, weil ESPHome ein Ereignis über 5120 Bytes verwirft und der
// Text darin zweimal steht (value und state):   V2;<erste Stunde>;<Stunden>;<Wechsel>
//  - Zeichen aus VL_ABC (64 Zeichen, je 6 Bit)
//  - Stunden: lückenlos ab <erste Stunde> (Unix-Zeit / 3600), je 3 Zeichen: 2 Zeichen Temperatur
//    (Wert = T × 10 + 200, 4095 = keine Daten), 1 Zeichen Brennerminuten (0 … 60, 63 = keine Daten).
//    Am Ende die laufende Stunde (vorläufig, Brenner hochgerechnet).
//  - Wechsel: je 4 Zeichen: 3 Zeichen Minuten ab <erste Stunde> × 60 (früher = 0), 1 Zeichen Halbstufe.
// 14 Tage voll: 1008 + höchstens 800 Zeichen.
static const char VL_ABC[] = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_";
inline std::string vl_text(const VerlaufStd &v, const VerlaufEv &ev, const VerlaufAkku &a) {
  uint32_t erste = 0, ende = 0;                                   // [erste, ende) aus dem Ring
  if (v.letzte) {
    const uint32_t von = v.letzte >= (uint32_t) VL_STD - 1 ? v.letzte - VL_STD + 1 : 1;
    for (uint32_t s = von; s <= v.letzte; s++)
      if (v.temp[s % VL_STD] != VL_LEER || v.bren[s % VL_STD] != VL_BLEER) { erste = s; break; }
    if (erste) ende = v.letzte + 1;
  }
  const bool akku = a.stunde && a.n_min > 0 && (!v.letzte || a.stunde > v.letzte);
  if (akku) {
    if (!erste) erste = a.stunde;
    if (a.stunde - erste >= (uint32_t) VL_STD) erste = a.stunde - VL_STD + 1;
  }
  const uint32_t bis = akku ? a.stunde + 1 : ende;
  if (!erste && ev.n && ev.n <= VL_EV) erste = ((ev.e[0] >> 4) + VL_EPOCH_MIN) / 60;   // nur Wechsel
  std::string out;
  out.reserve(24 + (bis > erste ? (bis - erste) * 3 : 0) + ev.n * 4);
  char z[24];
  snprintf(z, sizeof(z), "V2;%lu;", (unsigned long) erste);
  out += z;
  for (uint32_t s = erste; erste && s < bis; s++) {
    int tt = VL_LEER, bb = VL_BLEER;
    if (akku && s == a.stunde) {
      if (a.n_temp) tt = (int) lroundf(a.summe / a.n_temp * 10.0f);
      bb = (int) lroundf(a.bren_min * 60.0f / a.n_min);
    } else if (s < ende && s + VL_STD > v.letzte) {
      tt = v.temp[s % VL_STD]; bb = v.bren[s % VL_STD];
    }
    int w = 4095;                                                 // keine Daten
    if (tt != VL_LEER) w = tt + 200 < 0 ? 0 : (tt + 200 > 4094 ? 4094 : tt + 200);
    const int bm = bb == VL_BLEER ? 63 : (bb > 60 ? 60 : bb);
    out += VL_ABC[w >> 6]; out += VL_ABC[w & 63]; out += VL_ABC[bm];
  }
  out += ';';
  const uint32_t basis = erste * 60;                               // Unix-Minuten
  for (int i = 0; i < ev.n && i < VL_EV; i++) {
    const uint32_t um = (ev.e[i] >> 4) + VL_EPOCH_MIN;
    uint32_t m = um > basis ? um - basis : 0;
    if (m > 262143) m = 262143;
    out += VL_ABC[(m >> 12) & 63]; out += VL_ABC[(m >> 6) & 63]; out += VL_ABC[m & 63];
    out += VL_ABC[ev.e[i] & 15];
  }
  return out;
}

// ---------- Funk-Thermometer ThermoPro TP357S / TP35x (ab 1.9.0) ----------
// Das Thermometer sendet seine Werte alle paar Sekunden in der Bluetooth-Werbung (kein Koppeln nötig).
// Format wie ESPHome thermopro_ble (parse_tp3) und die Home-Assistant-Bibliothek thermopro-ble:
// Datensatz = Firmenkennung der Herstellerdaten (2 Byte, niedriges Byte zuerst) + Nutzdaten;
//   Byte 1–2  Temperatur × 10, int16 little endian (Byte 1 = hohes Byte der Firmenkennung!)
//   Byte 3    Luftfeuchte in %
//   Byte 4    Bits 0–1 Batterie: 0 = schwach (1 %), 1 = halb (50 %), 2 = voll (100 %), 3 = unbekannt
//   Byte 1–3 alle 0xFF = kein Messwert. Mindestens 6 Byte.
// Gerätename beginnt mit „TP3“ (z. B. „TP357S (2B54)“).
static const uint32_t FUNK_ALT_MS = 10UL * 60UL * 1000UL;   // so lange gilt der letzte Funkwert
static const uint32_t FUNK_SUCHE_MS = 15000;                // Suche: so lange das stärkste Gerät sammeln

inline bool tp_name_passt(const char *name) { return name && strncmp(name, "TP3", 3) == 0; }

// firma = Firmenkennung (uuid16 der Herstellerdaten), p/n = Nutzdaten.
// temp/feuchte NAN bei „kein Messwert“, akku -1 = unbekannt. false = Datensatz passt nicht.
inline bool tp_lesen(uint16_t firma, const uint8_t *p, size_t n, float &temp, float &feuchte, int &akku) {
  temp = NAN;
  feuchte = NAN;
  akku = -1;
  if (n + 2 < 6 || n + 2 > 24) return false;
  uint8_t d[24];
  d[0] = (uint8_t) (firma & 0xFF);
  d[1] = (uint8_t) (firma >> 8);
  memcpy(d + 2, p, n);
  if (d[1] != 0xFF || d[2] != 0xFF || d[3] != 0xFF) {
    temp = (float) (int16_t) (d[1] | (d[2] << 8)) * 0.1f;
    feuchte = (float) d[3];
  }
  static const int AKKU[4] = {1, 50, 100, -1};
  akku = AKKU[d[4] & 3];
  return true;
}

// Plausibel für einen Raum? (schützt vor fremden Geräten mit ähnlichem Namen)
inline bool tp_plausibel(float temp, float feuchte) {
  return !std::isnan(temp) && temp > -30.0f && temp < 70.0f && feuchte >= 0.0f && feuchte <= 100.0f;
}

// MAC als Zahl (wie ESPBTDevice::address_uint64: erstes Byte der Schreibweise = höchstwertig) <-> Text
inline std::string mac_text(uint64_t m) {
  char b[18];
  snprintf(b, sizeof(b), "%02X:%02X:%02X:%02X:%02X:%02X", (unsigned) (m >> 40) & 0xFF, (unsigned) (m >> 32) & 0xFF,
           (unsigned) (m >> 24) & 0xFF, (unsigned) (m >> 16) & 0xFF, (unsigned) (m >> 8) & 0xFF, (unsigned) m & 0xFF);
  return std::string(b);
}
// Eingabe wie „a4:c1:38:2b:54:0e“, „A4-C1-38-2B-54-0E“ oder „A4C1382B540E“ -> Zahl; 0 = leer/ungültig
inline uint64_t mac_zahl(const std::string &s) {
  uint64_t m = 0;
  int ziffern = 0;
  for (char c : s) {
    int v;
    if (c >= '0' && c <= '9') v = c - '0';
    else if (c >= 'a' && c <= 'f') v = c - 'a' + 10;
    else if (c >= 'A' && c <= 'F') v = c - 'A' + 10;
    else if (c == ':' || c == '-' || c == ' ') continue;
    else return 0;
    if (++ziffern > 12) return 0;
    m = (m << 4) | (uint64_t) v;
  }
  return ziffern == 12 ? m : 0;
}

// Zustand für Status-JSON und Anzeige
static const int FUNK_AUS = 0;        // Schalter „Funk-Thermometer“ aus
static const int FUNK_SUCHT = 1;      // keine MAC eingetragen: sucht ein TP3xx in der Nähe
static const int FUNK_OK = 2;         // Werte kommen an
static const int FUNK_WEG = 3;        // MAC bekannt, aber seit FUNK_ALT_MS nichts gehört (oder noch nie)
inline const char *funk_text(int z) {
  switch (z) {
    case FUNK_AUS: return "aus";
    case FUNK_SUCHT: return "sucht";
    case FUNK_OK: return "ok";
    case FUNK_WEG: return "kein Signal";
    default: return "?";
  }
}

// Gilt der letzte Funkwert noch? zuletzt = millis() des Empfangs (0 = nie). Überlauf von millis() ist egal.
inline bool funk_frisch(bool an, uint32_t zuletzt, uint32_t jetzt) {
  return an && zuletzt != 0 && (uint32_t) (jetzt - zuletzt) < FUNK_ALT_MS;
}
inline int funk_zustand(bool an, bool mac_bekannt, bool frisch) {
  if (!an) return FUNK_AUS;
  if (!mac_bekannt) return FUNK_SUCHT;
  return frisch ? FUNK_OK : FUNK_WEG;
}

// Sekunden -> „vor 8 s“, „vor 14 min“, „vor 3 h“, „vor 2 T“
inline std::string fmt_vor(uint32_t sek) {
  char b[20];
  if (sek < 60) snprintf(b, sizeof(b), "vor %u s", (unsigned) sek);
  else if (sek < 3600) snprintf(b, sizeof(b), "vor %u min", (unsigned) (sek / 60));
  else if (sek < 86400) snprintf(b, sizeof(b), "vor %u h", (unsigned) (sek / 3600));
  else snprintf(b, sizeof(b), "vor %u T", (unsigned) (sek / 86400));
  return std::string(b);
}

// Text für die Weboberfläche
inline std::string funk_zustand_text(int z, uint32_t zuletzt, uint32_t jetzt, bool such_fund) {
  switch (z) {
    case FUNK_AUS: return "aus";
    case FUNK_SUCHT: return such_fund ? "gefunden, prüfe weitere …" : "sucht …";
    case FUNK_OK: return "ok, letzter Wert " + fmt_vor((jetzt - zuletzt) / 1000);
    case FUNK_WEG:
      return zuletzt != 0 ? "kein Signal, letzter Wert " + fmt_vor((jetzt - zuletzt) / 1000)
                          : "kein Signal seit dem Start";
    default: return "?";
  }
}

}  // namespace hz
