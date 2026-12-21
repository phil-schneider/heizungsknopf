# Zieht die Lambdas des Funk-Thermometers (ab 1.9.0) aus heizung.yaml nach *.inc, die funk_test.cpp einbindet:
# Empfang (esp32_ble_tracker: on_ble_advertise), Suche/Zustand (interval 1s), Text „Funk MAC“ (on_value)
# und die Auswahl der Quelle („Raumtemperatur“, „Luftfeuchte“).
import os, textwrap
HIER = os.path.dirname(os.path.abspath(__file__))
y = open(os.path.join(HIER, '..', 'heizung.yaml'), encoding='utf-8').read()


def block_after(marker, schluessel, min_ind):
    i = y.index(marker)
    j = y.index(schluessel, i) + len(schluessel) + 1
    lines = []
    for ln in y[j:].split('\n'):
        if ln.strip() == '':
            lines.append('')
            continue
        if len(ln) - len(ln.lstrip()) < min_ind:
            break
        lines.append(ln)
    return textwrap.dedent('\n'.join(lines))


for name, marker, schluessel, ind in [
        ('funk_empfang', '  on_ble_advertise:', '- lambda: |-', 12),
        ('funk_sekunde', '  - interval: 1s', '- lambda: |-', 10),
        ('funk_mac_wert', '    id: funk_mac', '- lambda: |-', 10),
        ('funk_raumtemp', '    id: raumtemp\n', 'lambda: |-', 6),
        ('funk_feuchte', '    id: feuchte\n', 'lambda: |-', 6)]:
    open(os.path.join(HIER, name + '.inc'), 'w', encoding='utf-8').write(block_after(marker, schluessel, ind))
print('ok')
