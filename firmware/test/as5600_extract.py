# Zieht die Lambdas des Winkelsensors (interval 20ms) und von motor_fahren aus heizung.yaml
# nach poll.inc und motor_fahren.inc, die as5600_sim.cpp einbindet.
import os, textwrap
HIER = os.path.dirname(os.path.abspath(__file__))
y = open(os.path.join(HIER, '..', 'heizung.yaml')).read()
def block_after(marker):
    i = y.index(marker)
    j = y.index('- lambda: |-', i) + len('- lambda: |-\n')
    lines = []
    for ln in y[j:].split('\n'):
        if ln.strip() == '' : lines.append(''); continue
        ind = len(ln) - len(ln.lstrip())
        if ind < 10: break
        lines.append(ln)
    return textwrap.dedent('\n'.join(lines)).replace('${schritte_pro_grad}', '6.89')
open(os.path.join(HIER, 'poll.inc'), 'w').write(block_after('  - interval: 20ms'))
open(os.path.join(HIER, 'motor_fahren.inc'), 'w').write(block_after('  - id: motor_fahren'))
