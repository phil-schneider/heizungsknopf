"""Schaltplan (Netzlabel-Stil) direkt aus derselben Netzliste wie die Platine."""
import sys
sys.path.insert(0, '/home/claude/pcb')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch
from matplotlib.backends.backend_pdf import PdfPages
import design_main, design_panel
PARTS = design_main.PARTS

INK = '#1a1a1a'; NET = '#0b5cad'; PWR = '#b3261e'; MUTED = '#666666'
PWRNETS = {'VM', 'VIN', '+3V3', 'GND', '5VOUT'}

def netcol(n): return PWR if n in PWRNETS else NET

def label(ax, x, y, net, ha):
    if net is None:
        ax.text(x, y, 'NC', ha=ha, va='center', fontsize=6.5, color=MUTED); return
    ax.text(x, y, net, ha=ha, va='center', fontsize=7, color=netcol(net), fontweight='bold')

def ic(ax, x, y, ref, title, left, right, w=4.2, pitch=0.42):
    """left/right: Liste von (pin, name) -> Netz kommt aus PARTS."""
    pads = PARTS[ref][7]
    n = max(len(left), len(right))
    h = (n + 1) * pitch
    ax.add_patch(Rectangle((x, y - h), w, h, fill=False, lw=1.3, ec=INK))
    ax.text(x + w/2, y + 0.25, f'{ref}  {title}', ha='center', va='bottom', fontsize=8.5, fontweight='bold', color=INK)
    ax.text(x + w/2, y - h - 0.2, f'LCSC {PARTS[ref][2]}', ha='center', va='top', fontsize=6.5, color=MUTED)
    for i, (pin, name) in enumerate(left):
        yy = y - (i + 1) * pitch
        ax.plot([x - 0.6, x], [yy, yy], color=INK, lw=0.9)
        ax.text(x + 0.12, yy, name, ha='left', va='center', fontsize=6.5, color=INK)
        ax.text(x - 0.05, yy + 0.08, pin, ha='right', va='bottom', fontsize=5, color=MUTED)
        label(ax, x - 0.7, yy, pads.get(pin), 'right')
    for i, (pin, name) in enumerate(right):
        yy = y - (i + 1) * pitch
        ax.plot([x + w, x + w + 0.6], [yy, yy], color=INK, lw=0.9)
        ax.text(x + w - 0.12, yy, name, ha='right', va='center', fontsize=6.5, color=INK)
        ax.text(x + w + 0.05, yy + 0.08, pin, ha='left', va='bottom', fontsize=5, color=MUTED)
        label(ax, x + w + 0.7, yy, pads.get(pin), 'left')

def two(ax, x, y, ref, kind=None):
    """Zweipoliges Bauteil horizontal mit Netzlabels an beiden Enden."""
    key, val, lcsc = PARTS[ref][:3]
    pads = PARTS[ref][7]
    pins = list(pads.keys())
    a, b = pads[pins[0]], pads[pins[1]]
    kind = kind or ('R' if key.startswith('R') else 'C' if key.startswith('C') else
                    'D' if key in ('SMA', 'LED') else 'SW')
    ax.plot([x - 0.9, x - 0.3], [y, y], color=INK, lw=0.9)
    ax.plot([x + 0.3, x + 0.9], [y, y], color=INK, lw=0.9)
    if kind == 'R':
        ax.add_patch(Rectangle((x - 0.3, y - 0.1), 0.6, 0.2, fill=False, lw=1, ec=INK))
    elif kind == 'C':
        ax.plot([x - 0.3, x - 0.06], [y, y], color=INK, lw=0.9); ax.plot([x + 0.06, x + 0.3], [y, y], color=INK, lw=0.9)
        for dx in (-0.06, 0.06): ax.plot([x + dx, x + dx], [y - 0.18, y + 0.18], color=INK, lw=1.4)
        if key == 'CP63': ax.text(x - 0.17, y + 0.2, '+', fontsize=7, ha='center', color=INK)
    elif kind == 'D':
        # Pad 1 = Kathode. Anode links zeichnen, Kathode rechts
        a, b = pads['2'], pads['1']
        ax.plot([x - 0.3, x + 0.3], [y, y], color=INK, lw=0.9)
        ax.fill([x - 0.15, x - 0.15, x + 0.12], [y - 0.15, y + 0.15, y], color=INK)
        ax.plot([x + 0.14, x + 0.14], [y - 0.16, y + 0.16], color=INK, lw=1.4)
    else:
        ax.plot([x - 0.3, x - 0.25], [y, y], color=INK); ax.plot([x + 0.25, x + 0.3], [y, y], color=INK)
        ax.plot([x - 0.25, x + 0.22], [y, y + 0.16], color=INK, lw=1)
        ax.plot([x - 0.08, x + 0.08], [y + 0.28, y + 0.28], color=INK, lw=1)
    label(ax, x - 1.0, y, a, 'right'); label(ax, x + 1.0, y, b, 'left')
    ax.text(x, y + 0.24, f'{ref}  {val}', ha='center', va='bottom', fontsize=6.5, color=INK)

def panel(ax, x, y, w, h, title):
    ax.add_patch(FancyBboxPatch((x, y - h), w, h, boxstyle='round,pad=0.02,rounding_size=0.25',
                                fill=False, lw=0.8, ec='#9aa5b1', ls='--'))
    ax.text(x + 0.25, y - 0.3, title, ha='left', va='top', fontsize=9.5, fontweight='bold', color='#33495f')

fig = plt.figure(figsize=(16.54, 11.69))  # A3 quer
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 42); ax.set_ylim(0, 29.7); ax.axis('off')
ax.text(0.8, 29.0, 'Heizungs-Knopfsteller v2 – Hauptplatine (1/2)', fontsize=15, fontweight='bold', va='top', color=INK)
ax.text(0.8, 28.25, 'ESP32-C3-WROOM-02 + TMC2209, 12 V. Gleichnamige Netzlabels sind verbunden. '
        'Erzeugt aus derselben Netzliste wie das Layout (hauptplatine.kicad_pcb).',
        fontsize=8, va='top', color=MUTED)

# 1 Versorgung
panel(ax, 0.6, 27.4, 13.0, 8.4, '1  Versorgung 12 V → VM / 3,3 V')
ic(ax, 3.2, 26.0, 'J1', '12 V Schraubklemme', [], [('1', '+'), ('2', '−')], w=2.6)
two(ax, 9.8, 25.6, 'D1')
ic(ax, 3.2, 23.4, 'U3', 'K7803-1000R3', [('1', 'VIN'), ('2', 'GND')], [('3', 'VOUT 3V3')], w=3.0)
for i, r in enumerate(['C1', 'C4', 'C5']): two(ax, 10.6, 23.0 - i * 0.75, r)
two(ax, 3.4, 20.2, 'R16'); two(ax, 7.6, 20.2, 'LED2')

# 2 USB-C
panel(ax, 0.6, 18.6, 13.0, 6.4, '2  USB-C (nur Daten zum Flashen, keine Versorgung)')
ic(ax, 3.4, 17.2, 'J2', 'USB-C', [('A6', 'D+'), ('B6', 'D+'), ('A7', 'D−'), ('B7', 'D−')],
   [('A5', 'CC1'), ('B5', 'CC2'), ('A1', 'GND'), ('S1', 'Schirm'), ('A4', 'VBUS')], w=2.8)
two(ax, 10.6, 16.4, 'R5'); two(ax, 10.6, 15.6, 'R6')
ax.text(0.9, 12.6, 'VBUS ist nicht angeschlossen: Zum Flashen muss die 12-V-Versorgung anliegen.', fontsize=7, color=MUTED)

# 3 Steckverbinder
panel(ax, 0.6, 11.8, 13.0, 11.2, '3  Motor, Endschalter, Temperaturfühler')
ic(ax, 3.4, 10.4, 'J3', 'Motor (JST-XH 4)', [], [('1', 'A'), ('2', 'A'), ('3', 'B'), ('4', 'B')], w=3.2)
ic(ax, 3.4, 7.25, 'J4', 'Endschalter (XH 3)', [], [('1', 'GND'), ('2', 'SIG'), ('3', '3V3')], w=3.2)
two(ax, 10.6, 6.85, 'R12'); two(ax, 10.6, 6.1, 'C14')
ic(ax, 3.4, 4.2, 'J5', 'DS18B20 (XH 3)', [], [('1', 'GND'), ('2', 'DQ'), ('3', '3V3')], w=3.2)
two(ax, 10.6, 3.8, 'R13')
ax.text(0.9, 1.1, 'Spulenpaare: J3 Pin 1–2 = Spule A, Pin 3–4 = Spule B. Drehrichtung per Software umkehrbar.',
        fontsize=7, color=MUTED)

# 4 ESP32-C3
panel(ax, 14.1, 27.4, 13.4, 26.6, '4  ESP32-C3-WROOM-02-N4')
ic(ax, 18.6, 25.6, 'U1', 'ESP32-C3-WROOM-02-N4',
   [('1', '3V3'), ('2', 'EN'), ('3', 'IO4'), ('4', 'IO5'), ('5', 'IO6'), ('6', 'IO7'), ('7', 'IO8'), ('8', 'IO9'), ('9', 'GND')],
   [('18', 'IO0'), ('17', 'IO1'), ('16', 'IO2'), ('15', 'IO3'), ('14', 'IO19 D+'), ('13', 'IO18 D−'),
    ('12', 'IO21 TXD0'), ('11', 'IO20 RXD0'), ('10', 'IO10'), ('19', 'EPAD GND')], w=4.6, pitch=0.5)
parts_esp = ['C6', 'C7', 'R1', 'C8', 'SW1', 'R2', 'SW2', 'R3', 'R4', 'R15', 'LED1']
for i, r in enumerate(parts_esp): two(ax, 20.8, 18.6 - i * 0.8, r)
ax.text(14.4, 9.0, 'Belegung', fontsize=8, fontweight='bold', color=INK, va='top')
pinmap = ['IO0  STEP', 'IO1  DIR', 'IO3  ENN (Treiber aus = HIGH, Pull-up)', 'IO4  I2C SDA (Display, SHT40, AS5600)',
          'IO21 I2C SCL', 'IO2  Taster PLUS (Bedienteil)', 'IO8  Taster MINUS (Bedienteil)',
          'IO5  ENDSTOP (Pull-up, Schalter gegen GND)', 'IO6  DS18B20 (1-Wire, 4,7 k)', 'IO7  Status-LED',
          'IO10 UART TX → 1 k → PDN_UART', 'IO20 UART RX ← PDN_UART', 'IO9  BOOT-Taster', 'IO18/IO19 USB']
for i, t in enumerate(pinmap): ax.text(14.6, 8.4 - i * 0.5, t, fontsize=7, color=INK, family='monospace', va='top')

# 5 TMC2209
panel(ax, 28.0, 27.4, 13.4, 26.6, '5  Schrittmotortreiber TMC2209')
ic(ax, 32.4, 25.6, 'U2', 'TMC2209-LA-T',
   [('22', 'VS'), ('28', 'VS'), ('16', 'STEP'), ('19', 'DIR'), ('2', 'ENN'), ('14', 'PDN_UART'), ('11', 'DIAG'),
    ('15', 'VCC_IO'), ('17', 'VREF'), ('9', 'MS1_AD0'), ('10', 'MS2_AD1'), ('7', 'SPREAD'), ('13', 'CLK'), ('20', 'STDBY')],
   [('24', 'OA1'), ('21', 'OA2'), ('26', 'OB1'), ('1', 'OB2'), ('23', 'BRA'), ('27', 'BRB'), ('4', 'CPO'), ('5', 'CPI'),
    ('6', 'VCP'), ('8', '5VOUT'), ('12', 'INDEX'), ('25', 'N.C.'), ('3', 'GND'), ('18', 'GND'), ('29', 'EPAD')], w=4.4, pitch=0.48)
parts_tmc = ['R10', 'R11', 'C2', 'C3', 'C9', 'C10', 'C11', 'C12', 'C13', 'R8', 'R9', 'R7', 'R14']
for i, r in enumerate(parts_tmc): two(ax, 34.6, 16.6 - i * 0.72, r)
ax.text(28.3, 6.6, 'Hinweise', fontsize=8, fontweight='bold', color=INK, va='top')
notes = ['MS1/MS2 = GND: 1/8-Mikroschritt, UART-Adresse 0', 'SPREAD = GND: StealthChop (leise)',
         'VREF = 3,3 V · 4,7k/(10k+4,7k) ≈ 1,05 V', '→ Motorstrom ≈ 0,7 A eff. (ohne UART)',
         'Mehr Strom: R9 auf 6,8 k (≈ 0,9 A) oder 10 k (≈ 1,1 A)', 'Sense-Widerstände 0,12 Ω (ESPHome: rsense 0.12)',
         'Thermalpad mit 9 Vias auf GND-Fläche']
for i, t in enumerate(notes): ax.text(28.5, 6.0 - i * 0.55, t, fontsize=7, color=INK, va='top')

fig.savefig('/home/claude/pcb/out/schem1.png', dpi=80)

def newpage(title, sub):
    f = plt.figure(figsize=(16.54, 11.69))
    a = f.add_axes([0, 0, 1, 1]); a.set_xlim(0, 42); a.set_ylim(0, 29.7); a.axis('off')
    a.text(0.8, 29.0, title, fontsize=15, fontweight='bold', va='top', color=INK)
    a.text(0.8, 28.25, sub, fontsize=8, va='top', color=MUTED)
    return f, a

fig2, ax2 = newpage('Heizungs-Knopfsteller v2 – Hauptplatine (2/2)', 'Anschluss Bedienteil (RJ45, 1:1-Patchkabel) und Winkelsensor AS5600. Gleichnamige Netzlabels sind verbunden.')
panel(ax2, 0.6, 27.4, 20.0, 12.0, '6  Bedienteil-Anschluss (RJ45)')
ic(ax2, 4.0, 25.8, 'J6', 'RJ45 54602-908LF', [], [('1','SCL'),('2','GND'),('3','SDA'),('6','GND'),('4','3V3'),('5','GND'),('7','PLUS'),('8','MINUS')], w=3.4)
for i, r in enumerate(['R17','R18','R19','R20','C15']): two(ax2, 14.5, 25.2 - i * 0.85, r)
ax2.text(0.9, 16.4, 'Adernpaare (T568B): 1–2 SCL/GND, 3–6 SDA/GND, 4–5 3V3/GND, 7–8 Taster. I2C mit 100 kHz, Kabel bis 3 m.', fontsize=7.5, color=MUTED)
ax2.text(0.9, 15.9, 'R19/R20 schützen die Taster-Eingänge (Pull-ups R3/R4 auf Seite 1).', fontsize=7.5, color=MUTED)
panel(ax2, 21.4, 27.4, 20.0, 12.0, '7  Winkelsensor AS5600 (optional)')
ic(ax2, 25.0, 25.8, 'J7', 'JST-XH 4', [], [('1','GND'),('2','3V3'),('3','SCL'),('4','SDA')], w=3.0)
ax2.text(21.7, 21.6, 'Für ein AS5600-Modul an der Motorwelle (Magnet auf der Welle).', fontsize=7.5, color=MUTED)
ax2.text(21.7, 21.1, 'Gleicher I2C-Bus wie Display und SHT40, Adresse 0x36.', fontsize=7.5, color=MUTED)

PARTS = design_panel.PARTS
fig3, ax3 = newpage('Heizungs-Knopfsteller v2 – Bedienteil', 'Zwei Taster, Anschluss für 2,42-Zoll-OLED (SSD1309, I2C, 0x3C), Raumsensor SHT40 (0x44). Erzeugt aus bedienteil.kicad_pcb.')
panel(ax3, 0.6, 27.4, 20.0, 12.0, '1  Anschluss zur Hauptplatine')
ic(ax3, 4.0, 25.8, 'J1', 'RJ45 54602-908LF', [], [('1','SCL'),('2','GND'),('3','SDA'),('6','GND'),('4','3V3'),('5','GND'),('7','PLUS'),('8','MINUS')], w=3.4)
for i, r in enumerate(['C2','C3']): two(ax3, 14.5, 25.2 - i * 0.85, r)
panel(ax3, 21.4, 27.4, 20.0, 12.0, '2  Taster')
two(ax3, 26.0, 25.0, 'SW1', 'SW'); two(ax3, 26.0, 24.0, 'SW2', 'SW')
two(ax3, 26.0, 22.6, 'C4'); two(ax3, 26.0, 21.6, 'C5')
panel(ax3, 0.6, 14.6, 20.0, 12.0, '3  Display-Anschluss')
ic(ax3, 4.0, 13.0, 'J2', 'Stiftleiste 1×4', [], [('1','GND'),('2','VCC'),('3','SCL'),('4','SDA')], w=3.0)
ax3.text(0.9, 9.2, 'Passend für 2,42-Zoll-OLED-Module mit I2C und Pinfolge GND · VCC · SCL · SDA.', fontsize=7.5, color=MUTED)
ax3.text(0.9, 8.7, 'Verbindung mit 4 Dupont-Kabeln (Buchse–Buchse). Andere Pinfolge = Kabel umstecken.', fontsize=7.5, color=MUTED)
panel(ax3, 21.4, 14.6, 20.0, 12.0, '4  Raumsensor')
ic(ax3, 25.0, 13.0, 'U1', 'SHT40-AD1B-R2', [('1','SDA'),('2','SCL')], [('3','VDD'),('4','VSS')], w=3.4)
two(ax3, 34.0, 10.4, 'C1')

with PdfPages('/home/claude/pcb/v2/Schaltplan_v2.pdf') as pdf:
    pdf.savefig(fig); pdf.savefig(fig2); pdf.savefig(fig3)
fig2.savefig('/home/claude/pcb/out/schem2.png', dpi=80); fig3.savefig('/home/claude/pcb/out/schem3.png', dpi=80)

print('ok')
