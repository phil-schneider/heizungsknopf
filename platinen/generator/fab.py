import sys, csv, collections, pcbnew
sys.path.insert(0, '/home/claude/pcb')
import importlib, os
PARTS = importlib.import_module(os.environ['DESIGN']).PARTS
NAME = importlib.import_module(os.environ['DESIGN']).NAME
OUTD = os.environ['OUTD']
from fps import FP
b = pcbnew.LoadBoard(OUTD + '/' + NAME + '.kicad_pcb')
ao = b.GetDesignSettings().GetAuxOrigin()
toMM = pcbnew.ToMM
rows_cpl = []; groups = collections.OrderedDict()
for f in sorted(b.GetFootprints(), key=lambda f: f.GetReference()):
    ref = f.GetReference()
    key, val, lcsc, mpn = PARTS[ref][:4]
    if not lcsc: continue
    # Mittelpunkt: Bauteilkoerper (F.Fab), sonst Pads
    bb = None
    for g in f.GraphicalItems():
        if g.GetLayer() == pcbnew.F_Fab and isinstance(g, pcbnew.PCB_SHAPE):
            gb = g.GetBoundingBox()
            if bb is None: bb = gb
            else: bb.Merge(gb)
    if bb is None or key in ('C0603','C0805','R0603','R1206','LED','TMC','SW','SMA','SHT40'):
        c = f.GetPosition()
    else:
        c = bb.GetCenter()
    x = toMM(c.x - ao.x); y = toMM(ao.y - c.y)
    rot = f.GetOrientationDegrees() % 360
    side = 'Top' if f.GetLayer() == pcbnew.F_Cu else 'Bottom'
    rows_cpl.append([ref, '%.3fmm' % x, '%.3fmm' % y, side, '%g' % rot])
    lib, name = FP[key]
    k = (lcsc, name)
    g = groups.setdefault(k, {'refs': [], 'mpn': mpn, 'vals': []})
    g['refs'].append(ref)
    if val not in g['vals']: g['vals'].append(val)
with open(OUTD + '/' + NAME + '_CPL_JLCPCB.csv', 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['Designator','Mid X','Mid Y','Layer','Rotation']); w.writerows(rows_cpl)
with open(OUTD + '/' + NAME + '_BOM_JLCPCB.csv', 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['Comment','Designator','Footprint','LCSC Part #','MPN','Qty'])
    for (lcsc, name), g in groups.items():
        w.writerow([' / '.join(g['vals']), ','.join(g['refs']), name, lcsc, g['mpn'], len(g['refs'])])
print(len(rows_cpl), 'placements,', len(groups), 'BOM lines')
