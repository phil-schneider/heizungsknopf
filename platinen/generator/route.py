import sys, re, os, subprocess, pcbnew
sys.path.insert(0, '/home/claude/pcb')
import build, ses
import importlib, os
_D = importlib.import_module(os.environ.get('DESIGN', 'design'))
POWER_NETS, SUPPLY_NETS, BOARD_W, BOARD_H = _D.POWER_NETS, _D.SUPPLY_NETS, _D.BOARD_W, _D.BOARD_H

OUT = os.environ.get('OUTDIR', '/home/claude/pcb/out')
mm = pcbnew.FromMM

def patch_dsn(path):
    s = open(path).read()
    # Netzklassen ergaenzen: Leistung 0.3 mm, Versorgung 0.3 mm
    def cls(name, nets, width_um, clear_um=150):
        q = ' '.join(nets)
        return '    (class %s %s\n      (circuit (use_via Via[0-1]_600:300_um))\n      (rule (width %d) (clearance %d))\n    )\n' % (name, q, width_um, clear_um)
    # Netze aus der Default-Klasse entfernen
    m = re.search(r'\(class kicad_default(.*?)\(circuit', s, re.S)
    body = m.group(1)
    for n in POWER_NETS + SUPPLY_NETS:
        body = re.sub(r'(?<=\s)"?%s"?(?=\s)' % re.escape(n), ' ', body)
    s = s[:m.start(1)] + body + s[m.end(1):]
    s = s.replace('  (structure\n', '  (structure\n    (control (via_at_smd off))\n', 1)
    extra = cls('pwr', POWER_NETS, 300) + cls('sup', SUPPLY_NETS, 300)
    i = s.rfind('(class kicad_default')
    s = s[:i] + extra + s[i:]
    open(path, 'w').write(s)

def add_zones(b):
    gnd = b.FindNet('GND')
    for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
        z = pcbnew.ZONE(b)
        z.SetLayer(layer); z.SetNet(gnd)
        z.SetLocalClearance(mm(0.25))
        z.SetMinThickness(mm(0.2))
        z.SetThermalReliefGap(mm(0.3))
        z.SetThermalReliefSpokeWidth(mm(0.4))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THT_THERMAL)
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        ol = z.Outline(); ol.NewOutline()
        for (x, y) in [(0,0),(BOARD_W,0),(BOARD_W,BOARD_H),(0,BOARD_H)]:
            ol.Append(mm(100+x), mm(100+y))
        b.Add(z)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())

def attempt(passes):
    placed = OUT + '/placed.kicad_pcb'
    b = build.build(placed)
    b = pcbnew.LoadBoard(placed)
    pcbnew.ExportSpecctraDSN(b, OUT + '/board.dsn')
    patch_dsn(OUT + '/board.dsn')
    r = subprocess.run(['xvfb-run', '-a', 'java', '-jar', '/root/tools/freerouting.jar',
                        '-de', OUT + '/board.dsn', '-do', OUT + '/board.ses', '-mp', str(passes), '-mt', '1'],
                       capture_output=True, text=True, timeout=1500)
    open(OUT + '/freerouting.log', 'w').write(r.stdout + r.stderr)
    nt, nv = ses.import_ses(b, OUT + '/board.ses')
    add_zones(b)
    pcbnew.SaveBoard(OUT + '/routed.kicad_pcb', b)
    b = pcbnew.LoadBoard(OUT + '/routed.kicad_pcb')
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    pcbnew.SaveBoard(OUT + '/routed.kicad_pcb', b)
    pcbnew.WriteDRCReport(b, OUT + '/drc.rpt', pcbnew.EDA_UNITS_MILLIMETRES, True)
    rpt = open(OUT + '/drc.rpt').read()
    unc = int(re.search(r'Found (\d+) unconnected', rpt).group(1))
    errs = len(re.findall(r'Severity: error', rpt))
    print('passes', passes, 'tracks', nt, 'vias', nv, 'unconnected', unc, 'errors', errs, flush=True)
    return unc, errs

if __name__ == '__main__':
    for p in [60, 80, 60, 100, 70, 90]:
        unc, errs = attempt(p)
        if unc == 0 and errs == 0:
            break
