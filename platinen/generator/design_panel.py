# Bedienteil: 2 Taster, Anschluss fuer 2,42"-OLED (I2C), SHT40, RJ45 zur Hauptplatine
BOARD_W, BOARD_H = 48.0, 62.0
NAME = 'bedienteil'

PARTS = {
 'J1':  ('RJ45','HAUPTPLATINE','C2847314','54602-908LF', 19.72, 47.51, 0,
        {'1':'I2C_SCL','2':'GND','3':'I2C_SDA','4':'+3V3','5':'GND','6':'GND','7':'BTN_UP','8':'BTN_DN'}),
 'C2':  ('C0805','10uF 25V','C15850','CL21A106KAYNNNE', 37.5, 42.0, 90, {'1':'+3V3','2':'GND'}),
 'C3':  ('C0603','100nF','C14663','CC0603KRX7R9BB104', 40.0, 42.0, 90, {'1':'+3V3','2':'GND'}),
 'SW1': ('SW12','PLUS','C720351','TS-1003-BR07016', 17.75, 9.0, 0, {'1':'BTN_UP','2':'GND'}),
 'SW2': ('SW12','MINUS','C720351','TS-1003-BR07016', 17.75, 26.0, 0, {'1':'BTN_DN','2':'GND'}),
 'C4':  ('C0603','100nF','C14663','CC0603KRX7R9BB104', 34.5, 7.0, 90, {'1':'BTN_UP','2':'GND'}),
 'C5':  ('C0603','100nF','C14663','CC0603KRX7R9BB104', 34.5, 36.5, 90, {'1':'BTN_DN','2':'GND'}),
 'J2':  ('HDR4','OLED','C492403','PZ254V-11-04P', 4.0, 40.0, 0, {'1':'GND','2':'+3V3','3':'I2C_SCL','4':'I2C_SDA'}),
 'U1':  ('SHT40','SHT40-AD1B-R2','C2909890','SHT40-AD1B-R2', 43.5, 22.0, 0,
        {'1':'I2C_SDA','2':'I2C_SCL','3':'+3V3','4':'GND'}),
 'C1':  ('C0603','100nF','C14663','CC0603KRX7R9BB104', 43.5, 25.2, 0, {'1':'+3V3','2':'GND'}),
 'H1':  ('HOLE','M3','','', 4.0, 4.0, 0, {}),
 'H2':  ('HOLE','M3','','', 44.0, 4.0, 0, {}),
 'H3':  ('HOLE','M3','','', 4.0, 58.0, 0, {}),
 'H4':  ('HOLE','M3','','', 44.0, 58.0, 0, {}),
}

POWER_NETS = ['GND']
SUPPLY_NETS = ['+3V3']

# Thermische Entkopplung des Raumsensors: L-foermiger Fraesschlitz (x, y, b, h)
CUTOUT_POLYS = []
# Kurze feste Anbindungen am winzigen SHT40-Gehaeuse (ref, pad, dx, dy)
STUBS = [('U1','1',-1.2,0.0), ('U1','2',-1.2,0.0), ('U1','3',1.2,0.0), ('U1','4',1.2,0.0)]

SILK_LABELS = [
 ('+', 9.5, 11.5, 0, 4.0), ('−', 9.5, 28.5, 0, 4.0),
 ('OLED', 4.0, 36.8, 0, 1.0), ('GND', 8.2, 40.0, 0, 0.8), ('VCC', 8.2, 42.54, 0, 0.8),
 ('SCL', 8.2, 45.08, 0, 0.8), ('SDA', 8.2, 47.62, 0, 0.8),
 ('SHT40', 43.4, 18.6, 0, 0.8),
 ('Hauptplatine', 24.0, 40.8, 0, 1.0),
 ('Bedienteil v1', 24.0, 2.0, 0, 1.0),
]
JLC_POS = (24.0, 20.0)
