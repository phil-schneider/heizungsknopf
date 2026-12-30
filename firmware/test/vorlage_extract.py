# Zieht das Lambda „vorlage_laden“ aus heizung.yaml nach vorlage_laden.inc, das vorlage_test.cpp einbindet (ab 1.12.0).
import os, textwrap
HIER = os.path.dirname(os.path.abspath(__file__))
y = open(os.path.join(HIER, '..', 'heizung.yaml'), encoding='utf-8').read()
j = y.index('- lambda: |-\n', y.index('  - id: vorlage_laden\n')) + len('- lambda: |-\n')
zeilen = []
for ln in y[j:].split('\n'):
    if ln.strip() and len(ln) - len(ln.lstrip()) < 10:
        break
    zeilen.append(ln)
open(os.path.join(HIER, 'vorlage_laden.inc'), 'w', encoding='utf-8').write(textwrap.dedent('\n'.join(zeilen)))
