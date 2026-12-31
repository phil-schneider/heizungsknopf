# Zieht die Lambdas für die Stufenwahl (neu_berechnen, manuell_setzen, urlaub_setzen, taste und den
# Minutentakt on_time) aus heizung.yaml nach *.inc, die modus_test.cpp einbindet (ab 1.8.0).
import os, textwrap
HIER = os.path.dirname(os.path.abspath(__file__))
y = open(os.path.join(HIER, '..', 'heizung.yaml'), encoding='utf-8').read()
def block_after(marker, min_ind=10):
    i = y.index(marker)
    j = y.index('- lambda: |-', i) + len('- lambda: |-\n')
    lines = []
    for ln in y[j:].split('\n'):
        if ln.strip() == '': lines.append(''); continue
        ind = len(ln) - len(ln.lstrip())
        if ind < min_ind: break
        lines.append(ln)
    return textwrap.dedent('\n'.join(lines))
for name, marker, ind in [('neu_berechnen', '  - id: neu_berechnen', 10),
                          ('manuell_setzen', '  - id: manuell_setzen', 10),
                          ('urlaub_setzen', '  - id: urlaub_setzen', 10),
                          ('taste', '  - id: taste\n', 10),          # ab 1.11.0
                          ('login_setzen', '  - id: login_setzen\n', 10),   # ab 1.14.0, für login_test.cpp
                          ('on_time', '    on_time:', 14)]:
    open(os.path.join(HIER, name + '.inc'), 'w', encoding='utf-8').write(block_after(marker, ind))
