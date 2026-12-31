// Heizungs-Knopf – eigene Weboberfläche (wird von ESPHome als /0.js ausgeliefert), ab 1.7.0 mit Verlauf, ab 1.8.0 Modus Wochenplan / Manuell,
// ab 1.9.0 Funk-Thermometer (ThermoPro TP357S), ab 1.10.0 Wechsel „Manuell“ im Wochenplan (Text „17:00=M“),
// ab 1.12.0 Planvorlagen (ganze Wochenpläne mit Namen speichern und laden), ab 1.13.0 Luftfeuchte in der Display-Nachbildung
// Nutzt die ESPHome-REST-Schnittstelle und den Ereignisstrom /events.
(() => {
  const WT = ['Mo', 'Di', 'Mi', 'Do', 'Fr', 'Sa', 'So'];
  const WT_LANG = ['Montag', 'Dienstag', 'Mittwoch', 'Donnerstag', 'Freitag', 'Samstag', 'Sonntag'];
  const S = {};            // Zustände nach id ("number/Stufe" …)
  let st = {};             // geparster Status (JSON vom Gerät)
  let seite = 'start';     // 'start' | 'einst'
  let verbunden = false;
  let dlg = null;          // offener Dialog: {typ:'tag'|'urlaub'|'vl'|'vs', …}
  let angebot = null;      // ab 1.4.1: nach einem Update weichen Werte von der Sicherung ab {b, diffs}
  let offenSeit = 0;       // Zeitpunkt, seit dem der Ereignisstrom (wieder) verbunden ist

  // ---------- Helfer ----------
  const $ = (h) => { const t = document.createElement('template'); t.innerHTML = h.trim(); return t.content.firstChild; };
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const val = (id, d) => (S[id] && S[id].value !== undefined ? S[id].value : d);
  const num = (id, d) => { const v = parseFloat(val(id, NaN)); return isNaN(v) ? d : v; };
  const p2 = (n) => String(n).padStart(2, '0');
  const stufeTxt = (s) => (s <= 0 ? '✱' : (s % 1 ? Math.floor(s) + '½' : String(s)));          // 3.5 -> "3½"
  const stufeKomma = (s) => (s % 1 ? String(s).replace('.', ',') : String(s));                   // 3.5 -> "3,5" (wie Fusszeile am Display)
  const stufeGross = (s) => (s % 1 ? Math.floor(s) + '<span class="fr"><i>1</i><i>2</i></span>' : String(s));   // wie am Display
  const stufeGrenze = (s) => Math.min(7, Math.max(1, Math.round(s * 2) / 2));
  const hhmm = (ts) => { const d = new Date(ts * 1000); return p2(d.getHours()) + ':' + p2(d.getMinutes()); };
  const datum = (ts) => { const d = new Date(ts * 1000); return WT[(d.getDay() + 6) % 7] + ' ' + p2(d.getDate()) + '.' + p2(d.getMonth() + 1) + '.'; };
  const dauer = (sek) => {                  // Sekunden -> "3 Tage 04:12 h"
    if (isNaN(sek)) return '–';
    const t = Math.floor(sek / 86400), h = Math.floor(sek / 3600) % 24, m = Math.floor(sek / 60) % 60;
    return (t ? t + (t === 1 ? ' Tag ' : ' Tage ') : '') + p2(h) + ':' + p2(m) + ' h';
  };
  const farbe = (s) => { const a = [58, 44, 36], b = [255, 138, 42], f = s / 7; return 'rgb(' + a.map((x, i) => Math.round(x + (b[i] - x) * f)).join(',') + ')'; };

  async function post(domain, name, method, params) {
    const q = params ? '?' + new URLSearchParams(params).toString() : '';
    try {
      const r = await fetch('/' + domain + '/' + encodeURIComponent(name) + '/' + method + q, { method: 'POST' });
      if (!r.ok) meldung('Fehler ' + r.status);
      return r.ok;
    } catch (e) { meldung('Keine Verbindung'); return false; }
  }
  const setNum = (name, v) => post('number', name, 'set', { value: v });
  const sw = (name, an) => post('switch', name, an ? 'turn_on' : 'turn_off');
  const druck = (name) => post('button', name, 'press');

  // ---------- Einstellungen sichern und laden (ab 1.4.1) ----------
  // Alles, was man selbst einstellt. Nicht dabei: aktuelle Stufe, Boost/Urlaub-Restzeit, Testmodus und die
  // Kalibrierung des Winkelsensors (die macht die nächste Referenzfahrt). „Richtung umkehren“ steht am Ende,
  // weil danach eine Referenzfahrt nötig ist. Werte, die eine neue Firmware nicht mehr kennt, werden übersprungen.
  const VL = [1, 2, 3, 4, 5];                                              // ab 1.12.0: Plätze für Planvorlagen
  const SICH = WT.map((w) => 'text/Plan ' + w).concat(VL.map((n) => 'text/Vorlage ' + n), [
    'switch/Zeitplan',
    'number/Boost Dauer', 'number/Boost Stufe', 'number/Urlaub Stufe', 'time/Urlaub Heizen ab',
    'number/Helligkeit', 'number/Helligkeit gedimmt', 'number/Vorladung gedimmt',
    'switch/Display gedimmt an', 'time/Display an von', 'time/Display an bis',
    'switch/Display aus im Urlaub', 'number/Display um Wechsel',          // ab 1.5.0
    'switch/Tasten tauschen',                                               // ab 1.6.0
    'switch/Funk-Thermometer', 'text/Funk MAC',                             // ab 1.9.0
    'number/Temperatur Korrektur', 'number/Brenner Schwelle',
    'number/Position Stufe 7', 'number/Schritte je Stufe', 'number/Grenze Richtung 1',
    'number/Tempo hoch', 'number/Tempo runter', 'number/Strom Fahren', 'switch/SpreadCycle',
    'number/Strom Referenz', 'switch/Referenz taeglich', 'time/Referenz Uhrzeit',
    'switch/Winkelsensor', 'switch/Hand erkennen', 'number/Hand Schwelle', 'switch/Schrittverlust korrigieren',
    'number/Strom Test', 'number/Test Tempo',
    'switch/Richtung umkehren',
  ]);
  const SICH_TYP = 'heizung-einstellungen';
  const LS_KEY = 'hz-sicherung';
  const domain = (id) => id.slice(0, id.indexOf('/'));
  const nameVon = (id) => id.slice(id.indexOf('/') + 1);

  // Wert so, wie er in der Sicherung steht (Zahl, true/false, "HH:MM", Text); undefined = unbekannt/ungültig
  function normal(id, v) {
    switch (domain(id)) {
      case 'number': { const x = typeof v === 'number' ? v : parseFloat(v); return isFinite(x) ? x : undefined; }
      case 'switch': return typeof v === 'boolean' ? v : undefined;
      case 'time': { const m = /^(\d{1,2}):(\d{2})/.exec(String(v)); return m && +m[1] < 24 && +m[2] < 60 ? p2(+m[1]) + ':' + m[2] : undefined; }
      case 'text': return typeof v === 'string' && v.length <= (/^text\/Vorlage /.test(id) ? 180 : 60) ? v : undefined;
    }
    return undefined;
  }
  // aktueller Wert am Gerät; nur_frisch: nur Werte, die seit der letzten (Wieder-)Verbindung gekommen sind
  function geraet(id, nur_frisch) {
    const d = S[id];
    if (!d || (nur_frisch && d._t < offenSeit)) return undefined;
    if (domain(id) === 'switch') return typeof d.value === 'boolean' ? d.value : (d.state === 'ON' ? true : d.state === 'OFF' ? false : undefined);
    return normal(id, d.value !== undefined ? d.value : d.state);
  }
  const gleich = (a, b) => (typeof a === 'number' && typeof b === 'number' ? Math.abs(a - b) < 1e-6 : a === b);

  function sicherungErstellen() {
    const werte = {};
    SICH.forEach((id) => { const v = geraet(id, false); if (v !== undefined) werte[id] = v; });
    if (!WT.some((w) => werte['text/Plan ' + w] !== undefined)) return null;     // noch keine Daten vom Gerät
    return { typ: SICH_TYP, version: 1, erstellt: new Date().toISOString(),
      firmware: S['text_sensor/Firmware'] ? String(S['text_sensor/Firmware'].state || S['text_sensor/Firmware'].value || '') : '', werte };
  }
  function lokalLesen() { try { return JSON.parse(localStorage.getItem(LS_KEY) || 'null'); } catch (e) { return null; } }
  function lokalSchreiben(b) { try { localStorage.setItem(LS_KEY, JSON.stringify(b)); return true; } catch (e) { return false; } }
  function datei(b) {
    const d = new Date(b.erstellt), n = 'heizung-einstellungen-' + d.getFullYear() + '-' + p2(d.getMonth() + 1) + '-' + p2(d.getDate()) + '_' + p2(d.getHours()) + p2(d.getMinutes()) + '.json';
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([JSON.stringify(b, null, 2)], { type: 'application/json' }));
    a.download = n;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 5000);
  }
  const sichDatum = (b) => { const d = new Date(b.erstellt); return isNaN(d) ? '?' : p2(d.getDate()) + '.' + p2(d.getMonth() + 1) + '.' + d.getFullYear() + ' ' + p2(d.getHours()) + ':' + p2(d.getMinutes()); };

  // Welche Werte der Sicherung weichen vom Gerät ab? [{id, v}] in der Reihenfolge von SICH
  function abweichungen(b, nur_frisch) {
    const out = [];
    SICH.forEach((id) => {
      if (!b.werte || !(id in b.werte)) return;
      const v = normal(id, b.werte[id]), jetzt = geraet(id, nur_frisch);
      if (v === undefined || jetzt === undefined) return;            // ungültig oder in dieser Firmware nicht vorhanden
      if (!gleich(v, jetzt)) out.push({ id, v });
    });
    return out;
  }
  const kurzname = (id) => nameVon(id);

  async function sicherungLaden(b, nachfragen) {
    if (!b || b.typ !== SICH_TYP || !b.werte) { alert('Das ist keine Sicherung der Heizung.'); return; }
    const diffs = abweichungen(b, false);
    if (!diffs.length) { meldung('Alles schon so eingestellt'); return; }
    const richtung = diffs.some((x) => x.id === 'switch/Richtung umkehren');
    if (nachfragen && !confirm('Sicherung vom ' + sichDatum(b) + (b.firmware ? ' (Firmware ' + b.firmware.split(' ')[0] + ')' : '') + ' laden?\n\n' +
      diffs.length + ' Einstellung' + (diffs.length === 1 ? '' : 'en') + ' ändern sich:\n' + diffs.map((x) => '· ' + kurzname(x.id)).join('\n') +
      (richtung ? '\n\nDie Drehrichtung ändert sich – danach startet eine Referenzfahrt.' : ''))) return;
    let ok = 0;
    for (const x of diffs) {
      const n = nameVon(x.id);
      let r = false;
      switch (domain(x.id)) {
        case 'number': r = await setNum(n, x.v); break;
        case 'switch': r = await sw(n, x.v); break;
        case 'time': r = await post('time', n, 'set', { value: x.v + ':00' }); break;
        case 'text': r = await post('text', n, 'set', { value: x.v }); break;
      }
      if (r) ok++;
    }
    if (richtung) await druck('Referenzfahrt');
    meldung(ok === diffs.length ? ok + ' Einstellungen übernommen' : ok + ' von ' + diffs.length + ' übernommen');
  }

  // Nach dem (Wieder-)Verbinden: Gibt es eine Sicherung von kurz vor einem Update, und weicht das Gerät davon ab?
  let pruefVersuche = 0;
  function nachUpdatePruefen() {
    const b = lokalLesen();
    if (!b || !b.vorUpdate || !verbunden) return;
    if (fwLaeuft || Date.now() - fwFertig < 5000) return;          // altes Gerät startet gerade erst neu
    // erst entscheiden, wenn der Wochenplan nach dem Verbinden frisch angekommen ist
    if (WT.some((w) => geraet('text/Plan ' + w, true) === undefined)) {
      if (++pruefVersuche <= 10) setTimeout(nachUpdatePruefen, 2000);
      return;
    }
    pruefVersuche = 0;
    const diffs = abweichungen(b, true);
    if (!diffs.length) { delete b.vorUpdate; lokalSchreiben(b); angebot = null; }
    else angebot = { b, diffs };
    plane();
  }

  let mTimer;
  function meldung(t) {
    let m = document.getElementById('hz-toast');
    if (!m) { m = $('<div id="hz-toast"></div>'); document.body.appendChild(m); }
    m.textContent = t; m.className = 'an';
    clearTimeout(mTimer); mTimer = setTimeout(() => (m.className = ''), 2500);
  }

  // ---------- Wochenplan ----------
  // Ein Eintrag hat l = Stufe (1 … 7 in halben Schritten) oder l = 'M' (ab 1.10.0: Manuell, der Plan verstellt nichts)
  const istM = (l) => l === 'M';
  function parsePlan(txt) {
    const out = [];
    (txt || '').split(/[\s,;]+/).forEach((e) => {
      const m = /^(\d{1,2}):(\d{2})=(?:(\d)(\.5)?|([Mm]))$/.exec(e);       // ab 1.4.0 auch halbe Stufen: "17:00=3.5", ab 1.10.0 "17:00=M"
      if (!m || +m[1] >= 24 || +m[2] >= 60) return;
      if (m[5]) out.push({ min: +m[1] * 60 + +m[2], l: 'M' });
      else if (+m[3] <= 7) out.push({ min: +m[1] * 60 + +m[2], l: stufeGrenze(+m[3] + (m[4] ? 0.5 : 0)) });   // ab 1.1.1 kein ✱ mehr
    });
    return out.sort((a, b) => a.min - b.min).slice(0, 6);
  }
  const planTxt = (arr) => arr.slice().sort((a, b) => a.min - b.min).map((w) => p2(Math.floor(w.min / 60)) + ':' + p2(w.min % 60) + '=' + w.l).join(' ');
  const planTag = (d) => parsePlan(val('text/Plan ' + WT[d], ''));
  function letzteStufeVor(d, tagVon = planTag) {            // Stufe, die um 00:00 von Tag d gilt
    for (let b = 1; b <= 7; b++) { const p = tagVon((d - b + 7) % 7); if (p.length) return p[p.length - 1].l; }
    return null;
  }
  function leiste(arr, start, hoch) {
    let h = '<div class="leiste" style="height:' + hoch + 'px">';
    const pts = [{ min: 0, l: start }].concat(arr);
    pts.forEach((w, i) => {
      const ende = i + 1 < pts.length ? pts[i + 1].min : 1440;
      const b = ((ende - w.min) / 1440) * 100;
      if (b <= 0) return;
      const leer = w.l === null || w.l === undefined;
      if (istM(w.l)) { h += '<div class="lm" style="width:' + b + '%">' + (b > 6 ? 'M' : '') + '</div>'; return; }   // ab 1.10.0
      h += '<div style="width:' + b + '%;background:' + (leer ? 'var(--feld)' : farbe(w.l)) + ';color:' + (w.l >= 4 ? '#111' : '#ddd') + '">' + (b > 6 && !leer ? stufeTxt(w.l) : '') + '</div>';
    });
    return h + '</div>';
  }

  // ---------- Planvorlagen (ab 1.12.0) ----------
  // Text je Platz: "Name|Mo.Di.Mi.Do.Fr.Sa.So", je Wechsel 3 Zeichen (Minute × 16 + Halbstufe, 0 = Manuell).
  // Gleiches Format wie hz::vorlage_lesen in heizung_logik.h. Leer = Platz frei.
  const B64 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_';
  const vlCode = (woche) => woche.map((arr) => arr.map((w) => { const x = w.min * 16 + (istM(w.l) ? 0 : Math.round(w.l * 2)); return B64[x >> 12] + B64[(x >> 6) & 63] + B64[x & 63]; }).join('')).join('.');
  const woche = () => WT.map((w, d) => planTag(d));                       // aktueller Plan
  function vlLesen(n) {                   // -> {n, name, code, woche} oder null (frei/ungültig)
    const txt = String(val('text/Vorlage ' + n, '') || ''), p = txt.indexOf('|');
    if (p < 1) return null;
    const code = txt.slice(p + 1), tage = code.split('.');
    if (tage.length !== 7 || tage.some((t) => !/^([A-Za-z0-9_-]{3}){0,6}$/.test(t))) return null;
    return { n, name: txt.slice(0, p), code, woche: tage.map((t) => (t.match(/.{3}/g) || []).map((c) => {
      const x = [...c].reduce((a, z) => a * 64 + B64.indexOf(z), 0);
      return { min: x >> 4, l: x & 15 ? (x & 15) / 2 : 'M' };
    })) };
  }
  const vlAlle = () => VL.map(vlLesen).filter(Boolean);
  // Welche Vorlage gilt? Die zuletzt geladene; passt sie nicht mehr zum Plan, eine andere, die genau passt.
  function vlAktiv() {
    const code = vlCode(woche()), alle = vlAlle(), letzte = alle.find((v) => v.n === num('number/Vorlage aktiv', 0));
    const v = letzte && letzte.code === code ? letzte : alle.find((x) => x.code === code) || letzte;
    return v ? { v, gleich: v.code === code } : null;
  }
  // Name säubern: ohne „|“ und Steuerzeichen, höchstens 20 Zeichen und 40 Byte
  function vlName(s) {
    let z = [...String(s || '').replace(/[|\u0000-\u001f]/g, ' ').replace(/\s+/g, ' ').trim()].slice(0, 20);
    while (new TextEncoder().encode(z.join('')).length > 40) z.pop();
    return z.join('').trim();
  }
  const vlSetzen = (n, txt) => post('text', 'Vorlage ' + n, 'set', { value: txt });
  function vlVorschau(w) {
    return '<div class="vlw">' + w.map((arr, d) => '<small>' + WT[d] + '</small>' + leiste(arr, letzteStufeVor(d, (i) => w[i]), 9)).join('') + '</div>';
  }
  function ladenDialog() {
    const alle = vlAlle(), a = vlAktiv();
    let h = '<div class="blatt"><h2>Planvorlagen<a data-a="zu">✕</a></h2>';
    if (!alle.length) h += '<p>Noch keine Vorlage gespeichert.</p><p class="kl">Mit „Speichern als …“ den jetzigen Wochenplan unter einem Namen ablegen, z. B. „Normal“. Danach den Plan ändern und als „Ferien“ speichern.</p>';
    alle.forEach((v) => {
      const akt = a && a.v.n === v.n;
      h += '<div class="vlk"><div class="kt">' + esc(v.name) + (akt ? '<span>' + (a.gleich ? '✓ aktiv' : 'geladen, Plan seither geändert') + '</span>' : '') + '</div>' + vlVorschau(v.woche) +
        '<div class="zl"><button class="pr" data-a="vll" data-v="' + v.n + '"' + (akt && a.gleich ? ' disabled' : '') + '>Laden</button>' +
        '<button data-a="vlu" data-v="' + v.n + '">Umbenennen</button><button class="rot" data-a="vlx" data-v="' + v.n + '">Löschen</button></div></div>';
    });
    return h + '<p class="kl">' + alle.length + ' von ' + VL.length + ' Plätzen belegt.</p></div>';
  }
  function speichernDialog() {
    const alle = vlAlle(), voll = alle.length >= VL.length;
    let h = '<div class="blatt"><h2>Plan speichern<a data-a="zu">✕</a></h2>';
    if (voll) h += '<p>Alle ' + VL.length + ' Plätze sind belegt. Eine Vorlage überschreiben oder vorher eine löschen.</p>';
    else h += '<p class="kl">Neue Vorlage (höchstens 20 Zeichen)</p><input type="text" id="hz-vn" class="vln" maxlength="20" autocomplete="off" placeholder="z. B. Ferien">' +
      '<button class="voll pr" data-a="vsn">Als neue Vorlage speichern</button>';
    if (alle.length) {
      h += '<div class="kt" style="margin-top:16px">Vorhandene überschreiben</div>';
      alle.forEach((v) => (h += '<div class="ez"><span>' + esc(v.name) + '</span><button class="kl" data-a="vso" data-v="' + v.n + '">Überschreiben</button></div>'));
    }
    return h + '</div>';
  }
  // jetzigen Plan auf Platz n ablegen; danach ist diese Vorlage die aktive (gleicher Plan: Gerät ändert nichts)
  async function vlSpeichern(n, name) {
    const txt = name + '|' + vlCode(woche());
    dlg = null; zeichneDlg();
    if (await vlSetzen(n, txt) && await setNum('Vorlage aktiv', n)) meldung('„' + name + '“ gespeichert');
  }

  // ---------- Verlauf (ab 1.7.0) ----------
  // Text-Sensor „Verlauf“ (Format: hz::vl_text in heizung_logik.h):  V2;<erste Stunde>;<je Stunde 3 Zeichen>;<je Wechsel 4 Zeichen>
  const VL_ABC = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_';
  const VL_TAGE = [[1, '24 h'], [3, '3 Tage'], [7, '7 Tage'], [14, '14 Tage']];
  let vTage = 1, vZeiger = null, vRoh = null, vDaten = null;     // vZeiger = Stundennummer unter dem Fadenkreuz
  try { const t = +localStorage.getItem('hz-verlauf-tage'); if (VL_TAGE.some((x) => x[0] === t)) vTage = t; } catch (e) { /* egal */ }
  const komma = (x, n) => x.toFixed(n).replace('.', ',');

  function verlaufLesen() {
    const d = S['text_sensor/Verlauf'];
    const roh = d ? String(d.value !== undefined ? d.value : d.state || '') : null;
    if (roh === vRoh) return vDaten;
    vRoh = roh; vDaten = null;
    const m = roh && /^V2;(\d+);([A-Za-z0-9_-]*);([A-Za-z0-9_-]*)$/.exec(roh);
    if (!m) return null;
    const c = (z) => VL_ABC.indexOf(z), h0 = +m[1], hs = m[2], es = m[3];
    const temp = [], bren = [], ev = [];
    for (let i = 0; i + 2 < hs.length; i += 3) {
      const w = c(hs[i]) * 64 + c(hs[i + 1]), b = c(hs[i + 2]);
      temp.push(w === 4095 ? null : (w - 200) / 10);
      bren.push(b === 63 ? null : b);
    }
    for (let i = 0; i + 3 < es.length; i += 4)
      ev.push({ t: (h0 * 60 + c(es[i]) * 4096 + c(es[i + 1]) * 64 + c(es[i + 2])) * 60, s: c(es[i + 3]) / 2 });
    vDaten = { h0, temp, bren, ev };
    return vDaten;
  }
  function stufeUm(D, t) {               // Stufe zur Unix-Zeit t, null = unbekannt
    let s = null;
    for (const e of D.ev) { if (e.t <= t) s = e.s; else break; }
    return s;
  }

  function verlauf() {
    let h = '<div class="k" id="hz-verlauf"><div class="kt">Verlauf<span>stündlich · 14 Tage im Gerät</span></div>' +
      '<div class="seg vseg">' + VL_TAGE.map(([t, l]) =>
        '<button data-a="vt" data-v="' + t + '"' + (vTage === t ? ' class="an"' : '') + '>' + l + '</button>').join('') + '</div>';
    const D = verlaufLesen();
    if (!D) {
      const alt = verbunden && S['text_sensor/Status'] && !S['text_sensor/Verlauf'];
      return h + '<p class="kl">' + (alt ? 'Der Verlauf braucht Firmware 1.7.0 oder neuer.' : 'Noch keine Daten – der Verlauf füllt sich stündlich.') + '</p></div>';
    }
    const jetzt = st.t || Math.floor(Date.now() / 1000), von = jetzt - vTage * 86400;
    const W = Math.max(260, Math.min(460, wurzel.clientWidth || 390) - 52), L = 30, R = 4, PW = W - L - R;
    const X = (t) => L + ((t - von) / (jetzt - von)) * PW;
    // Stunden im Fenster
    const std = [];
    D.temp.forEach((t, i) => {
      const a = (D.h0 + i) * 3600, b = Math.min(a + 3600, jetzt);
      if (b > von && a < jetzt) std.push({ h: D.h0 + i, a, b, t, br: D.bren[i] });
    });
    const tw = std.filter((x) => x.t !== null).map((x) => x.t);
    let h2 = '';
    if (tw.length) {
      const mi = Math.min(...tw), ma = Math.max(...tw), avg = tw.reduce((p, x) => p + x, 0) / tw.length;
      const br = std.reduce((p, x) => p + (x.br || 0) * (x.b - x.a) / 3600, 0);
      h2 = '<div class="vkz"><div><b>' + komma(avg, 1) + '°</b><small>Ø Raum</small></div>' +
        '<div><b>' + komma(mi, 1) + ' – ' + komma(ma, 1) + '°</b><small>tiefste – höchste</small></div>' +
        '<div><b>' + Math.floor(br / 60) + ' h ' + p2(Math.round(br % 60)) + '</b><small>Brenner an</small></div></div>';
    }
    // Felder: Temperatur, Stufe, Brenner, Achse
    const TH = 132, SY = TH + 16, SH = 46, BY = SY + SH + 12, BH = 10, AY = BY + BH + 15, GH = AY + 2;
    const lo = tw.length ? Math.floor(Math.min(...tw) - 0.3) : 15, hi = tw.length ? Math.ceil(Math.max(...tw) + 0.3) : 25;
    const sch = hi - lo > 12 ? 4 : hi - lo > 6 ? 2 : 1;
    const Y = (t) => 6 + (1 - (t - lo) / Math.max(1, hi - lo)) * (TH - 12);
    let svg = '<svg class="vsvg" width="' + W + '" height="' + GH + '" viewBox="0 0 ' + W + ' ' + GH + '">';
    for (let t = lo; t <= hi; t += sch)
      svg += '<line class="vg" x1="' + L + '" x2="' + (W - R) + '" y1="' + Y(t) + '" y2="' + Y(t) + '"/>' +
        '<text class="vt" x="' + (L - 6) + '" y="' + (Y(t) + 3.5) + '" text-anchor="end">' + t + '°</text>';
    // Mitternacht (Ortszeit)
    const nacht = [];
    const d0 = new Date(von * 1000); d0.setHours(24, 0, 0, 0);
    for (const d = d0; d.getTime() / 1000 < jetzt; d.setDate(d.getDate() + 1)) nacht.push(d.getTime() / 1000);
    nacht.forEach((t) => (svg += '<line class="vm" x1="' + X(t) + '" x2="' + X(t) + '" y1="2" y2="' + (BY + BH) + '"/>'));
    if (vTage === 1) {
      nacht.forEach((t) => { const d = new Date(t * 1000); svg += '<text class="vt" x="' + (X(t) + 4) + '" y="12">' + WT[(d.getDay() + 6) % 7] + ' ' + d.getDate() + '.</text>'; });
      const d = new Date(von * 1000); d.setMinutes(0, 0, 0);
      for (; d.getTime() / 1000 < jetzt; d.setHours(d.getHours() + 1)) {
        const t = d.getTime() / 1000;
        if (t > von && d.getHours() % 6 === 0 && X(t) > L + 14 && X(t) < W - R - 14)
          svg += '<text class="vt" x="' + X(t) + '" y="' + AY + '" text-anchor="middle">' + p2(d.getHours()) + ':00</text>';
      }
    } else {
      const g = [von].concat(nacht, [jetzt]);
      for (let k = 0; k + 1 < g.length; k++) {
        if (X(g[k + 1]) - X(g[k]) < (vTage === 3 ? 34 : 15)) continue;
        const d = new Date((g[k] + 6 * 3600) * 1000);
        svg += '<text class="vt" x="' + (X(g[k]) + X(g[k + 1])) / 2 + '" y="' + AY + '" text-anchor="middle">' +
          (vTage === 14 ? WT[(d.getDay() + 6) % 7].slice(0, 1) : WT[(d.getDay() + 6) % 7] + (vTage === 3 ? ' ' + d.getDate() + '.' : '')) + '</text>';
      }
    }
    // Temperatur: Stundenmittel in der Stundenmitte, dazu der aktuelle Wert; Lücke, wo das Gerät aus war
    const pkt = std.map((x) => ({ t: Math.min(x.a + 1800, jetzt), v: x.t }));
    const live = num('sensor/Raumtemperatur', NaN);
    if (!isNaN(live) && pkt.length && pkt[pkt.length - 1].v !== null && pkt[pkt.length - 1].t < jetzt - 300) pkt.push({ t: jetzt, v: live });
    let pfad = '', zug = false;
    pkt.forEach((p) => {
      if (p.v === null) { zug = false; return; }
      pfad += (zug ? 'L' : 'M') + X(p.t).toFixed(1) + ' ' + Y(p.v).toFixed(1); zug = true;
    });
    svg += '<path class="vl" d="' + pfad + '"/>';
    if (pkt.length === 1 && pkt[0].v !== null) svg += '<circle class="vp" cx="' + X(pkt[0].t) + '" cy="' + Y(pkt[0].v) + '" r="3"/>';
    // Stufe als Treppe aus den Wechseln (minutengenau)
    svg += '<text class="vt" x="' + (L - 6) + '" y="' + (SY + 4) + '" text-anchor="end">7</text>' +
      '<text class="vt" x="' + (L - 6) + '" y="' + (SY + SH) + '" text-anchor="end">1</text>' +
      '<line class="vg" x1="' + L + '" x2="' + (W - R) + '" y1="' + (SY + SH) + '" y2="' + (SY + SH) + '"/>';
    const stufen = [];
    const s0 = stufeUm(D, von);
    if (s0 !== null) stufen.push({ t: von, s: s0 });
    D.ev.forEach((e) => { if (e.t > von && e.t < jetzt) stufen.push(e); });
    stufen.forEach((e, i) => {
      const x1 = X(e.t), x2 = X(i + 1 < stufen.length ? stufen[i + 1].t : jetzt), hh = Math.max(3, (e.s / 7) * SH);
      svg += '<rect x="' + x1.toFixed(1) + '" y="' + (SY + SH - hh).toFixed(1) + '" width="' + Math.max(0.8, x2 - x1).toFixed(1) +
        '" height="' + hh.toFixed(1) + '" fill="' + farbe(e.s) + '"/>';
    });
    // Brenner: je Stunde ein Balken, Höhe = Anteil der Stunde
    svg += '<rect class="vbg" x="' + L + '" y="' + BY + '" width="' + PW + '" height="' + BH + '" rx="2"/>';
    std.forEach((x) => {
      if (!x.br) return;
      const hh = Math.max(1.5, (x.br / 60) * BH), x1 = X(Math.max(x.a, von)), x2 = X(x.b);
      svg += '<rect class="vb" x="' + x1.toFixed(1) + '" y="' + (BY + BH - hh).toFixed(1) + '" width="' + Math.max(0.8, x2 - x1 - (vTage <= 3 ? 1 : 0)).toFixed(1) + '" height="' + hh.toFixed(1) + '"/>';
    });
    svg += '<text class="vt" x="' + (L - 6) + '" y="' + (BY + 8.5) + '" text-anchor="end">🔥</text>';
    // Fadenkreuz und Werte zur angetippten Stunde
    let tip = '';
    let z = null;                          // angetippte Stunde, sonst die nächste mit Daten (höchstens 3 h daneben)
    if (vZeiger !== null) std.forEach((x) => { if (Math.abs(x.h - vZeiger) <= 3 && (!z || Math.abs(x.h - vZeiger) < Math.abs(z.h - vZeiger))) z = x; });
    if (z) {
      const tm = Math.min(z.a + 1800, jetzt), x = X(tm);
      svg += '<line class="vz" x1="' + x + '" x2="' + x + '" y1="2" y2="' + (BY + BH) + '"/>';
      if (z.t !== null) svg += '<circle class="vp" cx="' + x + '" cy="' + Y(z.t) + '" r="4.5"/>';
      const da = new Date(z.a * 1000), sa = stufeUm(D, z.a), sb = stufeUm(D, Math.min(z.a + 3599, jetzt));
      const sTxt = sa === null && sb === null ? '–' : sa === sb || sa === null ? stufeTxt(sb) : stufeTxt(sa) + ' → ' + stufeTxt(sb);
      const links = Math.min(Math.max(x - 92, 0), W - 184);
      tip = '<div class="vtip" style="left:' + links + 'px">' +
        '<small>' + WT[(da.getDay() + 6) % 7] + ' ' + p2(da.getDate()) + '.' + p2(da.getMonth() + 1) + '. · ' + p2(da.getHours()) + '–' + p2((da.getHours() + 1) % 24) + ' Uhr' + (z.b < z.a + 3600 ? ' (bis jetzt)' : '') + '</small>' +
        '<div><i class="kt1"></i><b>' + (z.t === null ? '–' : 'Ø ' + komma(z.t, 1) + ' °C') + '</b></div>' +
        '<div><i style="background:' + farbe(sb || sa || 1) + '"></i><b>Stufe ' + sTxt + '</b><span>' + (z.br === null ? '' : '🔥 ' + Math.round(z.br) + ' min') + '</span></div></div>';
    }
    svg += '</svg>';
    return h + h2 + '<div class="vbox">' + tip + '<div class="vlab">Raumtemperatur</div>' + svg + '</div>' +
      '<div class="vleg"><span>Stufe</span><span class="vtr">1</span>' + [1, 2, 3, 4, 5, 6, 7].map((s) => '<i style="background:' + farbe(s) + '"></i>').join('') +
      '<span class="vtr">7</span><span style="margin-left:auto">🔥 Brenner</span></div>' +
      '<p class="kl">Antippen zeigt die Werte dieser Stunde.</p></div>';
  }
  function verlaufZeichnen() {             // nur die Karte neu (beim Antippen und Ziehen)
    const el = document.getElementById('hz-verlauf');
    if (el) el.outerHTML = verlauf();
  }
  function verlaufZeiger(e) {
    const svg = document.querySelector('#hz-verlauf .vsvg');
    if (!svg) return false;
    const r = svg.getBoundingClientRect(), W = r.width, L = 30, R = 4;
    const jetzt = st.t || Math.floor(Date.now() / 1000), von = jetzt - vTage * 86400;
    const t = von + ((e.clientX - r.left - L) / (W - L - R)) * (jetzt - von);
    const neu = Math.floor(Math.min(Math.max(t, von), jetzt - 1) / 3600);
    if (neu !== vZeiger) { vZeiger = neu; verlaufZeichnen(); }
    return true;
  }

  // ---------- Darstellung ----------
  function oled() {
    const s = st.s || 0, t = num('sensor/Raumtemperatur', NaN), f = num('sensor/Luftfeuchte', NaN);
    let fuss;
    if (st.tm) fuss = '🔧 Testmodus<small>' + Math.round(num('sensor/Knopfwinkel', 0)) + '°</small>';
    else if (st.hl) fuss = 'Referenzfahrt…';
    else if (st.hf) fuss = '⚠ Referenz?';
    else if (st.bl) fuss = '⚠ Motor blockiert?';
    else if (st.be) fuss = '🔥 Boost bis ' + hhmm(st.be) + '<small>→ ' + stufeKomma(st.b) + '</small>';
    else if (st.ue) fuss = '🧳 Urlaub bis ' + datum(st.ue).slice(3);
    else if (!st.zp) fuss = '<s>◷</s> Manueller Modus';
    else if (st.nt && (st.ov || st.pm)) fuss = '◷ ' + (st.nd ? st.nd + ' ' : '') + st.nt + ' → ' + (st.ns === 0 ? 'M' : stufeKomma(st.ns)) +
      '<small>' + (st.ov ? (st.hd ? 'von Hand' : 'geändert') : 'manuell') + '</small>';     // wie am Display (ab 1.10.0)
    else if (st.nt) fuss = '◷ ' + (st.nd ? st.nd + ' ' : '') + st.nt + ' → ' + (st.ns === 0 ? 'Manuell' : 'Stufe ' + stufeKomma(st.ns));
    else fuss = '◷ kein Wechsel';
    const uhr = st.t ? hhmm(st.t) : '--:--';
    return '<div class="oled"><div class="ok"><span>' + (verbunden ? '▂▄▆' : '✕') + '</span><span class="ouhr">' + uhr + '</span><span>' +
      (st.fk === 3 ? 'Thermometer?' : '<svg width="8" height="12" viewBox="0 0 8 12"><path fill="#f3f7ff" d="M4 0C5 3 8 5.5 8 8a4 4 0 0 1-8 0C0 5.5 3 3 4 0"/></svg> ' + (isNaN(f) ? '--' : Math.round(f)) + ' %') + '</span></div>' +
      '<div class="om"><b>' + stufeGross(s) + '</b><em>' + (isNaN(t) ? '--' : t.toFixed(1).replace('.', ',')) + '°</em></div>' +
      '<div class="of">' + fuss + '</div></div>';
  }

  function start() {
    const s = st.s || 0;
    let h = '<h1>Heizung</h1><p class="sub">' + untertitel() + '</p>';
    if (angebot) {           // ab 1.4.1: nach dem Update fehlen Einstellungen
      const n = angebot.diffs.length, namen = angebot.diffs.map((x) => kurzname(x.id));
      h += '<div class="k hinw"><div class="kt or">Nach dem Update<span>Sicherung ' + sichDatum(angebot.b).replace(/\.\d{4}/, '.') + '</span></div>' +
        '<p>' + n + ' Einstellung' + (n === 1 ? ' weicht' : 'en weichen') + ' von der Sicherung vor dem Update ab: ' +
        esc(namen.slice(0, 6).join(', ') + (n > 6 ? ' …' : '')) + '</p>' +
        '<div class="zl"><button data-a="sich_nein">So lassen</button><button class="pr" data-a="sich_zurueck">Wiederherstellen</button></div></div>';
    }
    if (st.lg === 2) h += '<div class="k hinw"><div class="kt or">Bitte Passwort ändern</div><p>Es gilt noch das öffentlich bekannte Standard-Passwort.</p>' +      // ab 1.14.0
      '<div class="zl"><button class="pr" data-a="lg">Passwort ändern …</button></div></div>';
    h += '<div class="k">' + oled() + '</div>';

    if (st.tm) {
      const w = Math.round(num('sensor/Knopfwinkel', 0));
      h += '<div class="k"><div class="kt or">Motortest<span>' + w + '° am Knopf (+ = wärmer)</span></div>' +
        '<div class="zl"><button data-a="btn" data-v="Test minus 90">−90°</button><button data-a="btn" data-v="Test minus 10">−10°</button>' +
        '<button data-a="btn" data-v="Test plus 10">+10°</button><button data-a="btn" data-v="Test plus 90">+90°</button></div>' +
        '<div class="ez"><span>Position (% von max.)</span><input type="number" inputmode="decimal" data-n="Test Position" min="0" max="100" step="1" value="' + num('number/Test Position', 0) + '"></div>' +
        '<div class="zl"><button class="rot" data-a="btn" data-v="Test Stopp">Stopp</button><button data-a="btn" data-v="Test Nullpunkt">Nullpunkt hier</button></div>' +
        '<p class="kl">Grad am Knopf, + = wärmer. Der Motor dreht 1,55-mal so weit. Wochenplan und Stufen bewegen den Motor im Testmodus nicht.</p>' +
        '<button class="voll" data-a="sw" data-v="Testmodus">Testmodus beenden (startet Referenzfahrt)</button></div>';
    }

    if (st.be) {
      const rest = Math.max(0, Math.round((st.be - (st.t || Date.now() / 1000)) / 60));
      h += '<div class="k"><div class="kt or">Boost läuft<span>noch ' + rest + ' min</span></div>' +
        '<div class="zl"><button data-a="boostplus">+30 min</button><button class="rot" data-a="boostaus">Beenden</button></div></div>';
    }
    if (st.ue) {
      h += '<div class="k"><div class="kt">Urlaub aktiv<span>noch ' + num('number/Urlaub Tage', 0) + ' Tage</span></div>' +
        '<p>bis ' + datum(st.ue) + ' · heizt ab ' + hhmm(st.ue) + ' · Stufe ' + stufeTxt(num('number/Urlaub Stufe', 1)) + '</p>' +
        '<div class="zl"><button data-a="urlaub">Ändern</button><button class="rot" data-a="urlaubaus">Beenden</button></div></div>';
    }

    // ab 1.8.0: Modus Wochenplan / Manuell (Schalter „Zeitplan“), direkt über der Stufe
    h += '<div class="k"><div class="kt">Modus' + (st.ue ? '<span>Urlaub bis ' + datum(st.ue).slice(3) + '</span>' : '') + '</div><div class="seg">' +
      '<button data-a="zp" data-v="1"' + (st.zp ? ' class="an"' : '') + '>' + (st.zp ? '✓ ' : '') + 'Wochenplan</button>' +
      '<button data-a="zp" data-v="0"' + (!st.zp ? ' class="an"' : '') + '>' + (!st.zp ? '✓ ' : '') + 'Manuell</button></div>' +
      '<p class="kl">' + (st.zp ? 'Eine Stufe von Hand gilt bis zum nächsten Wechsel im Plan.' : 'Die gewählte Stufe bleibt, bis sie von Hand geändert wird. Der Wochenplan ruht.') + '</p></div>';

    let hinweis = 'bleibt bis zur Änderung';
    if (st.be) hinweis = 'antippen beendet den Boost';
    else if (st.ue) hinweis = 'Urlaubsstufe';
    else if (st.zp && st.pm) hinweis = 'Plan: Manuell' + (st.nt && st.ns !== 0 ? ' bis ' + (st.nd ? st.nd + ' ' : '') + st.nt : '');   // ab 1.10.0
    else if (st.zp && st.nt) hinweis = 'gilt bis ' + (st.nd ? st.nd + ' ' : '') + st.nt;
    // ab 1.4.0: Regler in halben Stufen, dazu − / + (je ½)
    h += '<div class="k"><div class="kt">Stufe<span>' + hinweis + '</span></div><div class="regler">' +
      '<div class="rw"><button class="rd" data-a="stufe" data-v="' + stufeGrenze(s - 0.5) + '">−</button><b id="hz-sw">' + stufeTxt(s) + '</b>' +
      '<button class="rd" data-a="stufe" data-v="' + stufeGrenze(s + 0.5) + '">+</button></div>' +
      '<input type="range" data-n="Stufe" min="1" max="7" step="0.5" value="' + (s || 1) + '"><div class="ticks">';
    for (let i = 1; i <= 7; i++) h += '<span>' + i + '</span>';
    h += '</div></div></div>';

    if (!st.be) {
      h += '<div class="k"><div class="kt">Boost<span>Stufe ' + stufeTxt(num('number/Boost Stufe', 7)) + ', danach zurück</span></div><div class="zl">' +
        '<button class="bo" data-a="boost" data-v="30">30 min</button><button class="bo" data-a="boost" data-v="60">1 h</button><button class="bo" data-a="boost" data-v="120">2 h</button></div></div>';
    }
    if (!st.ue) h += '<div class="k"><div class="kt">Urlaub<span>aus</span></div><div class="zl"><button data-a="urlaub">Urlaub planen …</button></div></div>';

    // Wochenplan
    const jetzt = st.t ? new Date(st.t * 1000) : new Date();
    const heute = (jetzt.getDay() + 6) % 7, pos = ((jetzt.getHours() * 60 + jetzt.getMinutes()) / 1440) * 100;
    h += verlauf();                      // ab 1.7.0
    h += '<div class="k"><div class="kt">Wochenplan<span>' + (st.zp ? 'antippen zum Bearbeiten' : 'ruht (Modus Manuell) · bearbeiten') + '</span></div>';
    if (S['number/Vorlage aktiv']) {     // ab 1.12.0: Planvorlagen
      const a = vlAktiv();
      h += '<p class="vlz">Vorlage: <b>' + (a ? esc(a.v.name) + '</b>' + (a.gleich ? '' : ' (geändert)') : 'keine</b>') + '</p>' +
        '<div class="zl vlb"><button data-a="vl">Laden …</button><button data-a="vs">Speichern als …</button></div>';
    }
    for (let d = 0; d < 7; d++) {
      const p = planTag(d);
      h += '<div class="tag' + (d === heute ? ' heute' : '') + '" data-a="tag" data-v="' + d + '"><b>' + WT[d] + '</b><div class="tl">' + leiste(p, letzteStufeVor(d), 20) +
        (d === heute ? '<u style="left:' + pos + '%"></u>' : '') + '<small>' + (p.length ? p.map((w) => p2(Math.floor(w.min / 60)) + ':' + p2(w.min % 60)).join(' · ') : 'kein Wechsel') + '</small></div></div>';
    }
    h += '<div class="achse"><span>0</span><span>6</span><span>12</span><span>18</span><span>24 h</span></div></div>';
    h += '<div class="k zeile" data-a="einst"><span>Einstellungen</span><span>›</span></div>';
    return h;
  }

  function untertitel() {
    const t = num('sensor/Raumtemperatur', NaN);
    // ab 1.9.0: Herkunft nur nennen, wenn das Funk-Thermometer gerade nicht liefert
    const quelle = st.fk === 3 ? ' (Bedienteil, Funk-Thermometer ohne Signal)' : st.fk === 1 ? ' (Bedienteil, Funk-Thermometer wird gesucht)' : '';
    const temp = isNaN(t) ? '' : ' · Raum ' + t.toFixed(1).replace('.', ',') + ' °C' + quelle;
    if (!verbunden) return 'Verbindung wird aufgebaut …';
    if (st.tm) return 'Testmodus – Motor wird von Hand gesteuert' + (st.tu === 0 ? ' · Treiber antwortet nicht (UART)' : '');
    if (st.hl) return 'Referenzfahrt läuft';
    if (st.hf) return 'Fehler: Referenzfahrt fehlgeschlagen';
    if (st.tu === 0) return 'Warnung: Motortreiber antwortet nicht (UART)';
    if (st.bl) return 'Motor blockiert? Stufe nicht erreicht – Stufe neu wählen oder Referenzfahrt';
    if (st.as === 2) return 'Warnung: Winkelsensor sieht keinen Magneten';
    if (st.be) return 'Boost aktiv bis ' + hhmm(st.be);
    if (st.ue) return 'Urlaub bis ' + datum(st.ue);
    if (!st.zp) return 'Manueller Modus · Wochenplan ruht' + temp;
    if (st.pm) return 'Wochenplan · Manuell' + (st.nt && st.ns !== 0 ? ' bis ' + (st.nd ? st.nd + ' ' : '') + st.nt : '') + temp;   // ab 1.10.0: Plan verstellt nichts
    return 'Wochenplan aktiv' + (st.ov ? (st.hd ? ' · von Hand gedreht' : ' · manuell geändert') : '') + temp;
  }

  const EINST = [
    ['Boost & Urlaub'],
    ['Boost – Stufe', 'number', 'Boost Stufe', 1, 7, 0.5],
    ['Urlaub – Stufe', 'number', 'Urlaub Stufe', 1, 7, 0.5],
    ['Urlaub – heizen ab', 'time', 'Urlaub Heizen ab'],
    ['Anzeige'],
    ['Display-Helligkeit (%)', 'number', 'Helligkeit', 10, 100, 10],
    ['Helligkeit gedimmt (%)', 'number', 'Helligkeit gedimmt', 0, 50, 1],
    ['Vorladung gedimmt (1–15, kleiner = dunkler)', 'number', 'Vorladung gedimmt', 1, 15, 1],
    ['Gedimmt anlassen (Zeitfenster)', 'switch', 'Display gedimmt an'],
    ['… von', 'time', 'Display an von'],
    ['… bis', 'time', 'Display an bis'],
    ['Gedimmt an um Planwechsel (± min, 0 = nie)', 'number', 'Display um Wechsel', 0, 60, 1],   // ab 1.5.0
    ['Im Urlaub aus (Taste weckt)', 'switch', 'Display aus im Urlaub'],                          // ab 1.5.0
    ['Temperatur-Korrektur Bedienteil (°C)', 'number', 'Temperatur Korrektur', -15, 5, 0.5],
    ['Brenner-Schwelle (°C)', 'number', 'Brenner Schwelle', 25, 80, 1],
    ['Bedienteil'],                                                                               // ab 1.6.0
    ['Tasten tauschen (an für Gehäuse v0.5, aus für v0.4)', 'switch', 'Tasten tauschen'],
    ['Funk-Thermometer (ThermoPro TP357S)'],                                                      // ab 1.9.0
    ['Funk-Thermometer benutzen (schaltet Bluetooth ein)', 'switch', 'Funk-Thermometer'],
    ['Zustand', 'info', 'text_sensor/Funk Zustand'],
    ['Gerät (MAC, leer = automatisch suchen)', 'text', 'Funk MAC', 'automatisch'],
    ['Temperatur', 'info', 'sensor/Funk Temperatur'],
    ['Luftfeuchte', 'info', 'sensor/Funk Luftfeuchte'],
    ['Signal', 'info', 'sensor/Funk Signal'],
    ['Batterie', 'info', 'sensor/Funk Batterie'],
    ['Anderes Thermometer suchen', 'button', 'Funk neu suchen', 'Neu suchen'],
    ['Ab Werk ist das Funk-Thermometer aus; dann ist Bluetooth ganz abgeschaltet. Solange das Thermometer sendet, zeigen Display, Startseite und Verlauf seine Werte. Kommt 10 Minuten lang nichts, gilt wieder der Fühler im Bedienteil (mit der Temperatur-Korrektur), das Display zeigt dann oben „Thermometer?“. Die Suche nimmt das stärkste ThermoPro TP3xx in der Nähe; ein anderes Gerät kann man mit seiner MAC eintragen.', 'txt'],
    ['Mechanik (Schritte ab Anschlag 7)'],
    ['Position Stufe 7', 'number', 'Position Stufe 7', 0, 1000, 1],
    ['Schritte je Stufe (7 → 1)', 'number', 'Schritte je Stufe', 10, 1000, 1],
    ['Grenze Richtung 1', 'number', 'Grenze Richtung 1', 100, 2500, 10],
    ['Richtung umkehren', 'switch', 'Richtung umkehren'],
    ['Motor'],
    ['Tempo Richtung 7 (Schritte/s)', 'number', 'Tempo hoch', 50, 800, 10],
    ['Tempo Richtung 1 (Schritte/s)', 'number', 'Tempo runter', 50, 800, 10],
    ['Strom beim Fahren (mA)', 'number', 'Strom Fahren', 300, 1400, 50],
    ['SpreadCycle (mehr Kraft, summt)', 'switch', 'SpreadCycle'],
    ['Referenzfahrt (gegen Anschlag 7)'],
    ['Strom Referenzfahrt (mA)', 'number', 'Strom Referenz', 300, 1400, 50],
    ['Tägliche Referenzfahrt (nur ohne Winkelsensor)', 'switch', 'Referenz taeglich'],
    ['Referenzfahrt um', 'time', 'Referenz Uhrzeit'],
    ['Referenzfahrt jetzt', 'button', 'Referenzfahrt', 'Starten'],
    ['Winkelsensor AS5600 (optional)'],
    ['Winkelsensor benutzen', 'switch', 'Winkelsensor'],
    ['Zustand', 'info', 'text_sensor/Winkelsensor'],
    ['Drehen von Hand erkennen', 'switch', 'Hand erkennen'],
    ['Schwelle (Grad am Knopf)', 'number', 'Hand Schwelle', 2, 20, 1],
    ['Nachfahren, wenn Ziel nicht erreicht', 'switch', 'Schrittverlust korrigieren'],
    ['Stellung laut Sensor (Schritte ab 7)', 'info', 'sensor/Sensorposition'],
    ['Von Hand gedreht (seit Start)', 'info', 'sensor/Von Hand gedreht'],
    ['Nachgefahren (seit Start)', 'info', 'sensor/Schrittverluste'],
    ['Motortest (ohne Aufsatz)'],
    ['Testmodus', 'switch', 'Testmodus'],
    ['Test-Strom (mA)', 'number', 'Strom Test', 300, 1400, 50],
    ['Test-Tempo (Schritte/s)', 'number', 'Test Tempo', 50, 1500, 50],
    ['Diagnose'],
    ['Luftfeuchte', 'info', 'sensor/Luftfeuchte'],
    ['Temperatur Bedienteil (SHT40)', 'info', 'sensor/Temperatur Bedienteil'],                   // ab 1.9.0
    ['Luftfeuchte Bedienteil', 'info', 'sensor/Luftfeuchte Bedienteil'],
    ['Ofentemperatur', 'info', 'sensor/Ofentemperatur'],
    ['Brenner', 'info', 'binary_sensor/Brenner'],
    ['Motortreiber (UART)', 'info', 'binary_sensor/Treiber UART'],
    ['Motorposition (Schritte ab Anschlag 7)', 'info', 'sensor/Motorposition'],
    ['WLAN', 'info', 'text_sensor/WLAN Name'],
    ['WLAN-Signal', 'info', 'sensor/WLAN Signal'],
    ['IP-Adresse', 'info', 'text_sensor/IP'],
    ['Laufzeit', 'info', 'sensor/Laufzeit', 'dauer'],
    ['Letzter Neustart', 'info', 'text_sensor/Neustart Grund'],
    ['Firmware', 'info', 'text_sensor/Firmware'],
    ['ESPHome', 'info', 'text_sensor/ESPHome Version'],
    ['Gerät', 'button', 'Neustart', 'Neustart'],
    ['Anmeldung'],                                                                                // ab 1.14.0
    ['Benutzer und Passwort der Weboberfläche', 'akt', 'lg', 'Ändern …'],
    ['Vergessen? Am Bedienteil beide Tasten drücken → „Login zurücksetzen“. Dann gilt wieder das Passwort aus der Firmware.', 'txt'],
    ['Einstellungen sichern'],
    ['Wochenplan und alle Einstellungen als Datei', 'akt', 'sich_export', 'Sichern'],
    ['Aus einer Datei laden', 'akt', 'sich_import', 'Datei wählen …'],
    ['Sicherung in diesem Browser', 'lokal'],
    ['Vor jedem Firmware-Update sichert die Seite automatisch (Datei und Browser) und bietet danach an, fehlende Werte zurückzuholen. Nicht enthalten: Kalibrierung des Winkelsensors (macht die Referenzfahrt).', 'txt'],
    ['Firmware-Update'],
    ['Datei im OTA-Format (…ota.bin)', 'fw'],
  ];
  function einst() {
    let h = '<h1><a data-a="zurueck">←</a> Einstellungen</h1>', offen = false;
    EINST.forEach((e) => {
      if (e.length === 1) { h += (offen ? '</div>' : '') + '<div class="k"><div class="kt">' + e[0] + '</div>'; offen = true; return; }
      const [lab, typ, name] = e;
      let r = '';
      if (typ === 'number') r = '<input type="number" inputmode="decimal" data-n="' + esc(name) + '" min="' + e[3] + '" max="' + e[4] + '" step="' + e[5] + '" value="' + num('number/' + name, '') + '">';
      else if (typ === 'time') r = '<input type="time" data-t="' + esc(name) + '" value="' + String(val('time/' + name, '')).slice(0, 5) + '">';
      else if (typ === 'text') r = '<input type="text" class="mac" data-x="' + esc(name) + '" maxlength="17" autocomplete="off" spellcheck="false" placeholder="' + esc(e[3] || '') + '" value="' + esc(val('text/' + name, '')) + '">';
      else if (typ === 'switch') r = '<button class="sw' + (val('switch/' + name, false) ? ' an' : '') + '" data-a="sw" data-v="' + esc(name) + '"><i></i></button>';
      else if (typ === 'button') r = '<button class="kl" data-a="btn" data-v="' + esc(name) + '">' + e[3] + '</button>';
      else if (typ === 'fw') r = '<button class="kl" data-a="fw">Datei wählen …</button>';
      else if (typ === 'akt') r = '<button class="kl" data-a="' + name + '">' + e[3] + '</button>';
      else if (typ === 'lokal') { const b = lokalLesen(); r = b ? '<button class="kl" data-a="sich_lokal">' + sichDatum(b) + ' laden</button>' : '<span class="grau">keine</span>'; }
      else if (typ === 'txt') { h += '<p class="kl">' + lab + '</p>'; return; }
      else if (e[3] === 'dauer') r = '<span class="grau">' + dauer(num(name, NaN)) + '</span>';
      else { const sv = S[name] ? String(S[name].state) : '–'; r = '<span class="grau">' + esc(sv === 'NA' || /^nan/i.test(sv) ? '–' : sv) + '</span>'; }
      h += '<div class="ez"><span>' + lab + '</span>' + r + '</div>';
    });
    h += '</div><div class="k zeile" data-a="esp"><span>ESPHome-Standardliste anzeigen</span><span>›</span></div>';
    return h;
  }

  // ---------- Dialoge ----------
  function tagDialog() {
    const d = dlg;
    let h = '<div class="blatt"><h2>' + WT_LANG[d.tag] + '<a data-a="zu">✕</a></h2><div class="kt">Wechsel</div>';
    d.arr.forEach((w, i) => {
      const m = istM(w.l);
      h += '<div class="wz"><input type="time" data-w="' + i + '" value="' + p2(Math.floor(w.min / 60)) + ':' + p2(w.min % 60) + '">' +
        '<button class="rd" data-a="wl" data-v="' + i + ',-0.5">−</button><b>' + (m ? 'Manuell' : 'Stufe ' + stufeTxt(w.l)) + '</b><button class="rd" data-a="wl" data-v="' + i + ',0.5">+</button>' +
        (m ? '' : '<i style="width:' + (w.l * 5 + 4) + 'px;background:' + farbe(w.l) + '"></i>') +
        '<button class="rd mt' + (m ? ' an' : '') + '" data-a="wm" data-v="' + i + '" title="Manuell: ab hier verstellt der Plan nichts">M</button>' +
        '<button class="rd weg" data-a="wd" data-v="' + i + '">🗑</button></div>';
    });
    if (d.arr.some((w) => istM(w.l))) h += '<p class="kl">M = Manuell: Ab dieser Zeit verstellt der Plan nichts. Die Stufe bleibt, wie sie ist, und eine Stufe von Hand gilt bis zum nächsten Wechsel.</p>';
    else h += '<p class="kl">Taste M macht aus einem Wechsel „Manuell“: ab da verstellt der Plan nichts.</p>';
    if (d.arr.length < 6) h += '<button class="voll bl" data-a="wn">+ Wechsel hinzufügen (max. 6)</button>';
    h += '<p class="kl">Vorschau</p>' + leiste(d.arr.slice().sort((a, b) => a.min - b.min), letzteStufeVor(d.tag), 24);
    h += '<div class="kt" style="margin-top:16px">Übernehmen für</div><div class="chips">';
    for (let i = 0; i < 7; i++) if (i !== d.tag) h += '<button data-a="wk" data-v="' + i + '"' + (d.kopie.has(i) ? ' class="an"' : '') + '>' + WT[i] + '</button>';
    h += '</div><div class="zl"><button data-a="wkw">Alle Werktage</button><button data-a="wka">Ganze Woche</button></div>';
    h += '<button class="voll pr" data-a="ws">Speichern</button></div>';
    return h;
  }
  function urlaubDialog() {
    const d = dlg, heute = new Date(); heute.setHours(0, 0, 0, 0);
    const m0 = new Date(d.jahr, d.monat, 1), tage = new Date(d.jahr, d.monat + 1, 0).getDate(), versatz = (m0.getDay() + 6) % 7;
    let h = '<div class="blatt"><h2>Urlaub planen<a data-a="zu">✕</a></h2><p class="kl">Rückkehr wählen</p>' +
      '<div class="km"><b>' + m0.toLocaleDateString('de-CH', { month: 'long', year: 'numeric' }) + '</b><span><button class="rd" data-a="um" data-v="-1">‹</button><button class="rd" data-a="um" data-v="1">›</button></span></div><div class="kal">';
    WT.forEach((w) => (h += '<small>' + w + '</small>'));
    for (let i = 0; i < versatz; i++) h += '<span></span>';
    for (let t = 1; t <= tage; t++) {
      const dt = new Date(d.jahr, d.monat, t), n = Math.round((dt - heute) / 864e5);
      const cls = n <= 0 ? (n === 0 ? 'heute' : 'alt') : n > 60 ? 'alt' : n === d.tage ? 'ziel' : n < d.tage ? 'zw' : '';
      h += '<button class="' + cls + '"' + (n > 0 && n <= 60 ? ' data-a="ud" data-v="' + n + '"' : ' disabled') + '>' + t + '</button>';
    }
    const ziel = new Date(heute.getTime()); ziel.setDate(ziel.getDate() + d.tage);
    h += '</div><div class="ez"><span>Heizen ab</span><input type="time" id="hz-uz" value="' + d.zeit + '"></div>' +
      '<div class="ez"><span>Stufe während Urlaub</span><span><button class="rd" data-a="us" data-v="-0.5">−</button> <b>' + stufeTxt(d.stufe) + '</b> <button class="rd" data-a="us" data-v="0.5">+</button></span></div>' +
      '<div class="ez"><span>Dauer</span><span class="grau">' + d.tage + (d.tage === 1 ? ' Tag' : ' Tage') + ' · bis ' + datum(ziel.getTime() / 1000) + '</span></div>' +
      '<div class="zl"><button data-a="zu">Abbrechen</button><button class="pr" data-a="ustart">Urlaub starten</button></div></div>';
    return h;
  }

  function loginDialog() {                 // ab 1.14.0
    const feld = (id, lab, typ, ac, v) => '<div class="ez"><label for="' + id + '">' + lab + '</label><input type="' + typ + '" id="' + id + '" class="lgf" maxlength="' + (typ === 'text' ? 32 : 64) + '" autocomplete="' + ac + '" autocapitalize="none" spellcheck="false" value="' + esc(v) + '"></div>';
    return '<div class="blatt"><h2>Anmeldung ändern<a data-a="zu">✕</a></h2>' +
      feld('hz-lu', 'Benutzer', 'text', 'username', 'admin') + feld('hz-lp', 'Neues Passwort', 'password', 'new-password', '') + feld('hz-lq', 'Wiederholen', 'password', 'new-password', '') +
      '<p class="kl or" id="hz-lf"></p><p class="kl">Mindestens 8 Zeichen, ohne Umlaute. Beim Ändern geht das Passwort unverschlüsselt durchs Heimnetz: Nimm keines, das du auch woanders benutzt.</p>' +
      '<div class="zl"><button data-a="zu">Abbrechen</button><button class="pr" data-a="lgs">Speichern</button></div></div>';
  }
  async function loginSpeichern() {
    const f = (id) => document.getElementById(id), u = f('hz-lu').value.trim(), p = f('hz-lp').value;
    const fehler = !u ? 'Benutzer fehlt.' : !/^[\x21-\x7e]+$/.test(u) || /[:",\\]/.test(u) ? 'Benutzer: keine Leerzeichen, Umlaute oder : " , \\' :
      p.length < 8 ? 'Das Passwort braucht mindestens 8 Zeichen.' : !/^[\x20-\x7e]+$/.test(p) ? 'Passwort: bitte ohne Umlaute und Sonderzeichen wie € oder ß.' :
      p === 'heizung123' ? 'Das ist das bekannte Standard-Passwort.' : p !== f('hz-lq').value ? 'Die Passwörter sind verschieden.' : '';
    f('hz-lf').textContent = fehler;
    if (fehler) return;
    try {                                  // im Body statt in der Adresse, damit es in keinem Verlauf steht
      const r = await fetch('/text/Anmeldung/set', { method: 'POST', body: new URLSearchParams({ value: u + ':' + p }) });
      if (!r.ok) { f('hz-lf').textContent = 'Fehler ' + r.status; return; }
    } catch (e) { f('hz-lf').textContent = 'Keine Verbindung'; return; }
    dlg = null; zeichneDlg();
    meldung('Geändert – bitte neu anmelden');
    setTimeout(() => location.reload(), 2000);
  }

  // ---------- Zeichnen ----------
  let wurzel, dlgEl, geplant = false;
  function zeichne() {
    geplant = false;
    if (!wurzel) return;
    const akt = document.activeElement;
    if (akt && wurzel.contains(akt) && akt.tagName === 'INPUT') return;   // Eingabe nicht stören
    wurzel.innerHTML = seite === 'einst' ? einst() : start();
  }
  const plane = () => { if (!geplant) { geplant = true; setTimeout(zeichne, 80); } };
  function zeichneDlg() {
    dlgEl.className = dlg ? 'an' : '';
    dlgEl.innerHTML = dlg ? ({ tag: tagDialog, urlaub: urlaubDialog, vl: ladenDialog, vs: speichernDialog, lg: loginDialog })[dlg.typ]() : '';
  }
  function dlgLesen() {     // Eingabefelder in den Dialog-Zustand übernehmen
    if (!dlg) return;
    if (dlg.typ === 'tag') dlgEl.querySelectorAll('input[data-w]').forEach((i) => { const [a, b] = i.value.split(':'); if (b !== undefined) dlg.arr[+i.dataset.w].min = +a * 60 + +b; });
    else if (dlg.typ === 'urlaub') { const z = document.getElementById('hz-uz'); if (z && z.value) dlg.zeit = z.value; }
  }

  // ---------- Aktionen ----------
  async function aktion(a, v) {
    switch (a) {
      case 'stufe': await setNum('Stufe', v); break;
      case 'zp':                         // ab 1.8.0: Modus
        if ((v === '1') !== !!st.zp && await sw('Zeitplan', v === '1')) meldung(v === '1' ? 'Wochenplan – Stufe folgt dem Plan' : 'Manueller Modus – Stufe bleibt');
        break;
      case 'boost': await setNum('Boost Dauer', v); await sw('Boost', true); break;
      case 'boostplus': await druck('Boost plus 30'); break;
      case 'boostaus': await sw('Boost', false); break;
      case 'urlaubaus': await setNum('Urlaub Tage', 0); break;
      case 'einst': seite = 'einst'; scrollTo(0, 0); zeichne(); break;
      case 'zurueck': seite = 'start'; zeichne(); break;
      case 'sw': await sw(v, !val('switch/' + v, false)); break;
      case 'btn': if (v !== 'Neustart' || confirm('Gerät neu starten?')) { await druck(v); meldung('Gesendet'); } break;
      case 'fw': fwIn.click(); break;
      case 'lg': dlg = { typ: 'lg' }; zeichneDlg(); break;        // ab 1.14.0
      case 'lgs': await loginSpeichern(); break;
      // Sichern und Laden (ab 1.4.1)
      case 'sich_export': {
        const b = sicherungErstellen();
        if (!b) { meldung('Noch keine Daten vom Gerät'); break; }
        lokalSchreiben(b); datei(b); meldung('Gesichert'); zeichne();
        break;
      }
      case 'sich_import': sichIn.click(); break;
      case 'sich_lokal': await sicherungLaden(lokalLesen(), true); break;
      case 'sich_zurueck': {
        const b = angebot && angebot.b; angebot = null;
        if (b) { delete b.vorUpdate; lokalSchreiben(b); await sicherungLaden(b, false); }
        zeichne(); break;
      }
      case 'sich_nein': {
        const b = lokalLesen(); if (b) { delete b.vorUpdate; lokalSchreiben(b); }
        angebot = null; zeichne(); break;
      }
      case 'esp': {    // Standardliste von ESPHome nachladen (braucht Internet im Browser)
        if (document.querySelector('esp-app')) break;
        if (!customElements.get('esp-app') && !document.getElementById('hz-espjs')) {
          const sc = document.createElement('script');
          sc.id = 'hz-espjs'; sc.src = 'https://oi.esphome.io/v3/www.js';
          sc.onerror = () => meldung('Standardliste braucht Internet');
          document.body.appendChild(sc);
        }
        document.body.appendChild(document.createElement('esp-app'));
        break;
      }
      case 'tag': dlg = { typ: 'tag', tag: +v, arr: planTag(+v), kopie: new Set() }; zeichneDlg(); break;
      case 'urlaub': {
        const n = new Date(), t = st.ue ? Math.max(1, num('number/Urlaub Tage', 7)) : 7;
        const z = new Date(); z.setDate(z.getDate() + t);
        dlg = { typ: 'urlaub', tage: t, jahr: z.getFullYear(), monat: z.getMonth(), stufe: stufeGrenze(num('number/Urlaub Stufe', 1)), zeit: String(val('time/Urlaub Heizen ab', '12:00')).slice(0, 5) };
        void n; zeichneDlg(); break;
      }
      case 'vt': vTage = +v; vZeiger = null; try { localStorage.setItem('hz-verlauf-tage', String(vTage)); } catch (e) { /* egal */ } verlaufZeichnen(); break;
      case 'zu': dlg = null; zeichneDlg(); break;
      // Tag bearbeiten
      case 'wl': {
        dlgLesen(); const [i, r] = v.split(',').map(Number), w = dlg.arr[i];
        w.l = istM(w.l) ? stufeGrenze(w.alt || 3) : stufeGrenze(w.l + r);       // aus „Manuell“: zurück zur Stufe davor
        zeichneDlg(); break;
      }
      case 'wm': {                       // ab 1.10.0: Wechsel „Manuell“ ein/aus
        dlgLesen(); const w = dlg.arr[+v];
        if (istM(w.l)) w.l = stufeGrenze(w.alt || 3); else { w.alt = w.l; w.l = 'M'; }
        zeichneDlg(); break;
      }
      case 'wd': dlgLesen(); dlg.arr.splice(+v, 1); zeichneDlg(); break;
      case 'wn': { dlgLesen(); const l = dlg.arr.length ? dlg.arr[dlg.arr.length - 1] : { min: 5 * 60, l: 3 }; dlg.arr.push({ min: Math.min(1439, l.min + 60), l: l.l }); zeichneDlg(); break; }
      case 'wk': dlgLesen(); dlg.kopie.has(+v) ? dlg.kopie.delete(+v) : dlg.kopie.add(+v); zeichneDlg(); break;
      case 'wkw': dlgLesen(); [0, 1, 2, 3, 4].forEach((i) => i !== dlg.tag && dlg.kopie.add(i)); zeichneDlg(); break;
      case 'wka': dlgLesen(); [0, 1, 2, 3, 4, 5, 6].forEach((i) => i !== dlg.tag && dlg.kopie.add(i)); zeichneDlg(); break;
      case 'ws': {
        dlgLesen();
        const txt = planTxt(dlg.arr), ziele = [dlg.tag].concat([...dlg.kopie]);
        dlg = null; zeichneDlg();
        let ok = true;
        for (const d of ziele) ok = (await post('text', 'Plan ' + WT[d], 'set', { value: txt })) && ok;
        if (ok) meldung('Gespeichert');
        break;
      }
      // Planvorlagen (ab 1.12.0)
      case 'vl': case 'vs': dlg = { typ: a }; zeichneDlg(); break;
      case 'vll': {
        const x = vlLesen(+v), akt = vlAktiv();
        if (!x) break;
        const offen = woche().some((t) => t.length) && !(akt && akt.gleich);     // jetziger Plan ist in keiner Vorlage gespeichert
        if (!confirm('Vorlage „' + x.name + '“ laden?\n\n' + (offen ? 'Achtung: Der jetzige Wochenplan ist' + (akt ? ' gegenüber „' + akt.v.name + '“ geändert und' : '') + ' nicht als Vorlage gespeichert und geht verloren.' : 'Sie ersetzt den jetzigen Wochenplan.'))) break;
        dlg = null; zeichneDlg();
        if (await setNum('Vorlage aktiv', x.n)) meldung('„' + x.name + '“ geladen' + (st.zp ? '' : ' – ruht (Modus Manuell)'));
        break;
      }
      case 'vlu': {
        const x = vlLesen(+v); if (!x) break;
        const roh = prompt('Neuer Name (höchstens 20 Zeichen)', x.name); if (roh === null) break;
        const name = vlName(roh);
        if (!name) { meldung('Bitte einen Namen eingeben'); break; }
        if (vlAlle().some((y) => y.n !== x.n && y.name.toLowerCase() === name.toLowerCase())) { meldung('Diesen Namen gibt es schon'); break; }
        if (name !== x.name && await vlSetzen(x.n, name + '|' + x.code)) meldung('Umbenannt');
        break;
      }
      case 'vlx': {
        const x = vlLesen(+v);
        if (x && confirm('Vorlage „' + x.name + '“ löschen?\n\nDer jetzige Wochenplan bleibt, wie er ist.') && await vlSetzen(x.n, '')) meldung('Gelöscht');
        break;
      }
      case 'vsn': {
        const name = vlName(document.getElementById('hz-vn').value);
        if (!name) { meldung('Bitte einen Namen eingeben'); break; }
        const da = vlAlle().find((y) => y.name.toLowerCase() === name.toLowerCase());
        if (da) { if (confirm('„' + da.name + '“ gibt es schon. Überschreiben?')) await vlSpeichern(da.n, da.name); break; }
        const frei = VL.find((n) => !vlLesen(n));
        if (frei) await vlSpeichern(frei, name);
        break;
      }
      case 'vso': { const x = vlLesen(+v); if (x && confirm('„' + x.name + '“ mit dem jetzigen Wochenplan überschreiben?')) await vlSpeichern(x.n, x.name); break; }
      // Urlaub
      case 'um': { dlgLesen(); const d = new Date(dlg.jahr, dlg.monat + +v, 1); dlg.jahr = d.getFullYear(); dlg.monat = d.getMonth(); zeichneDlg(); break; }
      case 'ud': dlgLesen(); dlg.tage = +v; zeichneDlg(); break;
      case 'us': dlgLesen(); dlg.stufe = stufeGrenze(dlg.stufe + +v); zeichneDlg(); break;
      case 'ustart': {
        dlgLesen();
        const d = dlg; dlg = null; zeichneDlg();
        await post('time', 'Urlaub Heizen ab', 'set', { value: d.zeit + ':00' });
        await setNum('Urlaub Stufe', d.stufe);
        if (await setNum('Urlaub Tage', d.tage)) meldung('Urlaub gestartet');
        break;
      }
    }
  }

  // ---------- Firmware-Update (ESPHome web_server OTA, POST /update) ----------
  let fwLaeuft = false, fwFertig = 0, fwIn = null, sichIn = null;   // Dateiauswahl liegt ausserhalb von #hz, damit Neuzeichnen sie nicht löscht
  function fwUpdate(f) {
    if (fwLaeuft) return;
    if (!/\.bin$/i.test(f.name)) { alert('Bitte eine .bin-Datei wählen.'); return; }
    if (/factory/i.test(f.name)) {
      alert('Das ist eine Datei im „Factory format“. Die ist nur für das erste Flashen per USB (web.esphome.io).\n\nFür das Update hier im Device Builder „Manual download“ → „OTA format“ wählen (Datei …ota.bin).');
      return;
    }
    if (!confirm('Firmware „' + f.name + '“ (' + Math.round(f.size / 1024) + ' kB) hochladen?\n\nVorher werden Wochenplan und Einstellungen gesichert (Datei und dieser Browser). Das Gerät startet danach neu. Während des Updates die Seite offen lassen und den Strom nicht trennen.')) return;
    // ab 1.4.1: Sicherung vor dem Update; nach dem Neustart vergleicht nachUpdatePruefen() damit
    const b = sicherungErstellen();
    if (b) { b.vorUpdate = Date.now(); lokalSchreiben(b); datei(b); }
    else if (!confirm('Die Einstellungen konnten nicht gesichert werden (noch keine Daten vom Gerät). Trotzdem aktualisieren?')) return;
    fwLaeuft = true;
    const fd = new FormData();
    fd.append('update', f, f.name);
    const x = new XMLHttpRequest();
    x.open('POST', '/update');
    x.upload.onprogress = (e) => { if (e.lengthComputable) meldung('Update ' + Math.round((e.loaded / e.total) * 100) + ' %'); };
    x.onload = () => {
      fwLaeuft = false;
      fwFertig = Date.now();
      if (x.status === 200 && /Successful/i.test(x.responseText)) meldung('Update erfolgreich – Gerät startet neu …');
      else alert('Update fehlgeschlagen: ' + (x.responseText || ('HTTP ' + x.status)));
    };
    x.onerror = () => { fwLaeuft = false; alert('Update fehlgeschlagen: keine Verbindung.'); };
    meldung('Update 0 %');
    x.send(fd);
  }

  // ---------- Start ----------
  const CSS = `
  :root{--bg:#121212;--karte:#1e1e1e;--feld:#2a2a2a;--rand:#3d3d3d;--txt:#e6e6e6;--grau:#9a9a9a;--akz:#2fa8ef;--or:#ff8a2a}
  @media(prefers-color-scheme:light){:root{--bg:#f2f3f5;--karte:#fff;--feld:#eceef1;--rand:#cfd3d9;--txt:#1b1d21;--grau:#6b7280;--akz:#0b7fc7}}
  body{margin:0;background:var(--bg);color:var(--txt);font:15px/1.4 system-ui,Roboto,sans-serif;-webkit-tap-highlight-color:transparent}
  #hz{max-width:460px;margin:0 auto;padding:14px 10px 40px}
  #hz h1{font-size:26px;margin:6px 8px 0}#hz h1 a{cursor:pointer;margin-right:8px}.sub{color:var(--grau);font-size:13px;margin:2px 8px 14px}
  .k{background:var(--karte);border-radius:16px;padding:14px 16px;margin-bottom:12px}.k p{margin:6px 0}
  .kt{color:var(--akz);font-weight:600;font-size:16px;display:flex;justify-content:space-between;align-items:baseline;margin-bottom:10px}
  .kt span{color:var(--grau);font-weight:400;font-size:12px}.kt.or{color:var(--or)}.kt.or span{color:var(--txt);font-weight:600;font-size:13px}
  .kl{color:var(--grau);font-size:12px}.grau{color:var(--grau)}
  button{font:inherit;color:var(--txt);background:var(--feld);border:1px solid var(--rand);border-radius:12px;padding:10px;cursor:pointer}
  button:active{filter:brightness(1.3)}
  .zl{display:flex;gap:10px}.zl button{flex:1}
  .rot{background:#3a1c1c;border-color:#d9534f;color:#ff8f8a;font-weight:600}.bo{background:#3a2416;border-color:var(--or);color:var(--or);font-weight:600}
  .pr{background:var(--akz);border-color:var(--akz);color:#06131c;font-weight:600}.bl{background:transparent;border-color:var(--akz);color:var(--akz)}
  .voll{display:block;width:100%;margin-top:12px;padding:13px}
  .stufen{display:grid;grid-template-columns:repeat(7,1fr);gap:6px}.stufen button{padding:12px 0;font-size:18px}
  .rw{display:flex;align-items:center;justify-content:center;gap:28px;margin:2px 0 10px}.rw b{font-size:40px;min-width:90px;text-align:center;color:var(--or)}.rw .rd{width:48px;height:48px;font-size:24px}
  .regler input{display:block;box-sizing:border-box;width:100%;accent-color:var(--or);margin:0;padding:0}.ticks{display:flex;justify-content:space-between;color:var(--grau);font-size:12px;padding:2px 4px 0}
  .stufen .an{border:2px solid var(--or);color:#111;font-weight:700}
  .seg{display:flex;background:var(--feld);border:1px solid var(--rand);border-radius:22px;padding:2px}
  .seg button{flex:1;border:1px solid transparent;background:none;border-radius:20px;padding:9px}.seg .an{background:#173246;border-color:var(--akz);color:var(--akz);font-weight:600}
  .oled{background:#050505;color:#f3f7ff;border-radius:10px;padding:10px 12px;font-family:"DejaVu Sans",Verdana,sans-serif}
  .ok{display:flex;justify-content:space-between;font-size:14px;border-bottom:2px solid #f3f7ff;padding-bottom:4px}.ok span:first-child{font-size:10px;letter-spacing:-1px}.ok .ouhr{margin:0 auto 0 15%}
  .om{display:flex;align-items:flex-end;gap:10px;padding:6px 0 8px;border-bottom:2px solid #f3f7ff}.om b{font-size:72px;line-height:.95;display:flex;align-items:flex-start}.fr{display:inline-flex;flex-direction:column;align-items:center;font-size:26px;line-height:1.05;margin:8px 0 0 4px}.fr i{font-style:normal}.fr i:first-child{border-bottom:3px solid #f3f7ff;padding:0 2px}
  .om em{font-style:normal;font-size:44px;margin-left:auto;line-height:1.1}.bk{display:flex;align-items:flex-end;gap:4px;padding-bottom:6px}
  .bk i{width:6px;border:1.5px solid #f3f7ff;box-sizing:border-box}.bk i.v{background:#f3f7ff}
  .of{font-size:18px;padding-top:6px;display:flex;gap:6px;align-items:baseline}.of small{margin-left:auto;font-size:12px}
  .tag{display:flex;gap:10px;padding:6px 6px 4px;border-radius:10px;cursor:pointer}.tag.heute{background:rgba(47,168,239,.14)}.tag.heute>b{color:var(--akz)}
  .tag>b{width:26px;padding-top:1px}.tl{flex:1;position:relative}.tl small{color:var(--grau);font-size:11px}.tl u{position:absolute;top:-3px;width:2px;height:26px;background:var(--txt)}
  .leiste{display:flex;gap:1px;border-radius:4px;overflow:hidden}.leiste div{font-size:11.5px;font-weight:700;display:flex;align-items:center;justify-content:center;min-width:0}
  .achse{display:flex;justify-content:space-between;color:var(--grau);font-size:10px;margin:4px 6px 0 42px}
  .zeile{display:flex;justify-content:space-between;cursor:pointer}
  .ez{display:flex;justify-content:space-between;align-items:center;gap:10px;padding:9px 0;border-top:1px solid var(--rand)}
  input{font:inherit;color:var(--txt);background:var(--feld);border:1px solid var(--rand);border-radius:8px;padding:7px 8px}input[type=number]{width:74px}
  .sw{width:46px;height:26px;border-radius:13px;padding:0;position:relative}.sw i{position:absolute;left:3px;top:3px;width:18px;height:18px;border-radius:50%;background:#bdbdbd;transition:.15s}
  .sw.an{background:#17486a;border-color:var(--akz)}.sw.an i{left:23px;background:var(--akz)}
  #hz-dlg{display:none;position:fixed;inset:0;background:rgba(0,0,0,.6);z-index:10;align-items:flex-end;justify-content:center}#hz-dlg.an{display:flex}
  .blatt{background:var(--karte);width:100%;max-width:460px;max-height:92vh;overflow:auto;border-radius:22px 22px 0 0;padding:18px 18px 24px;box-sizing:border-box}
  .blatt h2{margin:0 0 10px;font-size:20px;display:flex;justify-content:space-between}.blatt h2 a{color:var(--grau);cursor:pointer}
  .wz{display:flex;align-items:center;gap:8px;padding:8px 0;border-top:1px solid var(--rand)}.wz b{min-width:76px;text-align:center;white-space:nowrap}.wz i{height:14px;border-radius:3px}
  .rd{width:34px;height:34px;border-radius:50%;padding:0}.weg{margin-left:auto;border:none;background:none}
  .wz .rd,.wz input,.wz i{flex:none}
  @media(max-width:400px){.wz{gap:6px}.wz i{display:none}.wz b{min-width:64px}.wz .weg{width:28px}}
  .mt{margin-left:auto;flex:none;font-weight:700;font-size:13px}.mt.an{background:#173246;border-color:var(--akz);color:var(--akz)}.mt+.weg{margin-left:0}
  .leiste .lm{background:repeating-linear-gradient(135deg,var(--feld) 0 5px,var(--rand) 5px 7px);color:var(--txt)}
  .chips{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:10px}.chips button{border-radius:18px;padding:7px 15px}.chips .an{background:#173246;border-color:var(--akz);color:var(--akz);font-weight:600}
  .km{display:flex;justify-content:space-between;align-items:center}.kal{display:grid;grid-template-columns:repeat(7,1fr);row-gap:4px;margin:8px 0 12px;text-align:center}
  .kal small{color:var(--grau);padding-bottom:4px}.kal button{border:none;background:none;border-radius:0;padding:8px 0}.kal .alt{color:var(--grau);opacity:.5}
  .kal .heute{outline:1px solid var(--grau);border-radius:50%}.kal .zw{background:#173246}.kal .ziel{background:var(--akz);color:#06131c;font-weight:700;border-radius:0 18px 18px 0}
  #hz-toast{position:fixed;left:50%;bottom:24px;transform:translateX(-50%);background:#333;color:#fff;padding:10px 18px;border-radius:20px;opacity:0;transition:.2s;z-index:20;pointer-events:none}#hz-toast.an{opacity:1}
  .hinw{border:1px solid var(--or)}
  .k .vlz{margin:0 0 8px}.vlb{margin-bottom:10px}.vlb button{padding:8px}button:disabled{opacity:.45;cursor:default}
  .vlk{border-top:1px solid var(--rand);padding:12px 0}.vlk .kt{margin-bottom:6px}.vlk .zl{gap:8px}.vlk .zl button{padding:9px 4px;font-size:14px}.vln{width:100%;box-sizing:border-box;padding:11px}
  .vlw{display:grid;grid-template-columns:20px 1fr;gap:2px 8px;align-items:center;margin-bottom:10px}.vlw small{color:var(--grau);font-size:10px;line-height:1.1}.vlw .leiste div{font-size:0}
  input.mac{width:150px;font-family:ui-monospace,Menlo,monospace;font-size:13px;text-transform:uppercase}input.lgf{width:170px;font-size:15px}p.or{color:var(--or)}.ok .om2{font-size:11px;align-self:center}
  .vseg{margin-bottom:12px}.vseg button{padding:9px 2px;white-space:nowrap}
  .vkz{display:flex;gap:8px;margin-bottom:14px}.vkz div{flex:1;background:var(--feld);border-radius:10px;padding:7px 9px}.vkz b{display:block;font-size:16px;white-space:nowrap}.vkz small{color:var(--grau);font-size:11px}
  .vbox{position:relative}.vlab{color:var(--grau);font-size:11px;margin:0 0 2px 30px}.vsvg{display:block;touch-action:pan-y;cursor:crosshair;-webkit-user-select:none;user-select:none}
  .vg{stroke:var(--rand);stroke-width:1}.vm{stroke:var(--rand);stroke-width:1;stroke-dasharray:2 3}.vt{fill:var(--grau);font-size:10px}
  .vl{fill:none;stroke:var(--akz);stroke-width:2;stroke-linejoin:round;stroke-linecap:round}.vbg{fill:var(--feld)}.vb{fill:var(--or)}
  .vz{stroke:var(--txt);stroke-width:1}.vp{fill:var(--akz);stroke:var(--karte);stroke-width:2}
  .vtip{position:absolute;top:22px;z-index:2;width:184px;white-space:nowrap;box-sizing:border-box;background:var(--karte);border:1px solid var(--rand);border-radius:10px;padding:6px 10px;box-shadow:0 4px 14px rgba(0,0,0,.35);pointer-events:none}
  .vtip small{color:var(--grau);font-size:11px}.vtip div{display:flex;align-items:center;gap:7px;font-size:14px}.vtip i{width:12px;height:3px;border-radius:2px}.vtip .kt1{background:var(--akz)}.vtip span{margin-left:auto;color:var(--grau);font-size:12px}
  .vleg{display:flex;align-items:center;gap:3px;color:var(--grau);font-size:11px;margin:6px 0 0 30px}.vleg i{width:12px;height:8px;border-radius:2px}.vleg .vtr{margin:0 3px}
  #hz-verlauf>.kl{margin:8px 0 0 30px}
  @media(prefers-color-scheme:light){.seg .an,.chips .an,.kal .zw,.mt.an{background:#d6ebfa}.sw.an{background:#bfe0f5}.vtip{box-shadow:0 4px 14px rgba(0,0,0,.12)}}
  esp-app{display:block;margin-top:20px}`;

  function init() {
    const alt = document.querySelector('esp-app');     // Standardliste erst auf Wunsch laden
    if (alt) alt.remove();
    if (!document.querySelector('meta[name=viewport]')) document.head.appendChild($('<meta name="viewport" content="width=device-width,initial-scale=1">'));
    document.title = 'Heizung';
    document.head.appendChild($('<style>' + CSS + '</style>'));
    wurzel = $('<div id="hz"></div>'); dlgEl = $('<div id="hz-dlg"></div>');
    document.body.prepend(dlgEl); document.body.prepend(wurzel);
    fwIn = $('<input type="file" accept=".bin" style="display:none">');
    document.body.appendChild(fwIn);
    fwIn.addEventListener('change', () => { const f = fwIn.files && fwIn.files[0]; fwIn.value = ''; if (f) fwUpdate(f); });
    sichIn = $('<input type="file" accept=".json,application/json" style="display:none">');
    document.body.appendChild(sichIn);
    sichIn.addEventListener('change', () => {
      const f = sichIn.files && sichIn.files[0]; sichIn.value = '';
      if (!f) return;
      f.text().then((t) => { let b; try { b = JSON.parse(t); } catch (e) { alert('Die Datei ist keine gültige Sicherung.'); return; } sicherungLaden(b, true); });
    });

    // Verlauf: antippen oder ziehen zeigt die Werte einer Stunde (ab 1.7.0)
    let vZiehen = false;
    wurzel.addEventListener('pointerdown', (e) => { if (e.target.closest('.vsvg')) { vZiehen = true; verlaufZeiger(e); } });
    document.addEventListener('pointermove', (e) => {
      if (vZiehen || (e.pointerType === 'mouse' && e.target.closest && e.target.closest('.vsvg'))) verlaufZeiger(e);
    });
    const vEnde = () => { vZiehen = false; };
    document.addEventListener('pointerup', vEnde); document.addEventListener('pointercancel', vEnde);
    document.body.addEventListener('click', (e) => {
      if (e.target === dlgEl) { dlg = null; zeichneDlg(); return; }
      if (vZeiger !== null && e.target.closest('#hz-verlauf') && !e.target.closest('.vsvg, [data-a]')) { vZeiger = null; verlaufZeichnen(); return; }
      const el = e.target.closest('[data-a]');
      if (el && (wurzel.contains(el) || dlgEl.contains(el))) aktion(el.dataset.a, el.dataset.v);
    });
    wurzel.addEventListener('input', (e) => {       // Stufen-Regler: Wert beim Schieben anzeigen
      const i = e.target, b = document.getElementById('hz-sw');
      if (i.type === 'range' && b) b.textContent = stufeTxt(+i.value);
    });
    wurzel.addEventListener('change', (e) => {
      const i = e.target;
      if (i.dataset.n) setNum(i.dataset.n, i.value).then((ok) => ok && meldung('Gespeichert'));
      else if (i.dataset.t && i.value) post('time', i.dataset.t, 'set', { value: i.value + ':00' }).then((ok) => ok && meldung('Gespeichert'));
      else if (i.dataset.x !== undefined) post('text', i.dataset.x, 'set', { value: i.value.trim() }).then((ok) => ok && meldung(i.value.trim() ? 'Gespeichert' : 'Sucht automatisch'));   // ab 1.9.0
      i.blur();
    });

    const es = new EventSource('/events');
    es.onopen = () => { verbunden = true; offenSeit = Date.now(); pruefVersuche = 0; setTimeout(nachUpdatePruefen, 3000); plane(); };
    es.onerror = () => { verbunden = false; plane(); };
    es.addEventListener('state', (e) => {
      let d; try { d = JSON.parse(e.data); } catch (x) { return; }
      if (!d || !d.id) return;
      d._t = Date.now();
      S[d.id] = d;
      if (d.id === 'text_sensor/Status') { try { st = JSON.parse(d.value || d.state); } catch (x) { /* ignorieren */ } }
      if (dlg && dlg.typ === 'vl' && /^(text\/(Vorlage|Plan) |number\/Vorlage)/.test(d.id)) zeichneDlg();   // ab 1.12.0
      plane();
    });
    zeichne();
    setInterval(plane, 30000);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
