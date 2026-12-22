import sys, pcbnew
sys.path.insert(0, '/home/claude/pcb')
from fps import FP, LIB
import importlib, os
_D = importlib.import_module(os.environ.get('DESIGN', 'design'))
globals().update({k: v for k, v in vars(_D).items() if not k.startswith('_')})

OX, OY = 100.0, 100.0          # Board-Offset im KiCad-Koordinatensystem
mm = pcbnew.FromMM
def P(x, y): return pcbnew.VECTOR2I(mm(OX + x), mm(OY + y))

def build(out):
    b = pcbnew.CreateEmptyBoard()
    b.SetCopperLayerCount(2)
    ds = b.GetDesignSettings()
    ds.m_TrackMinWidth = mm(0.15)
    ds.m_MinClearance = mm(0.15)
    ds.m_ViasMinSize = mm(0.6)
    ds.m_MinThroughDrill = mm(0.3)
    ds.m_CopperEdgeClearance = mm(0.3)
    ds.m_HoleClearance = mm(0.25)
    ds.m_HoleToHoleMin = mm(0.25)
    nc = ds.m_NetSettings.m_DefaultNetClass
    nc.SetClearance(mm(0.15)); nc.SetTrackWidth(mm(0.25))
    nc.SetViaDiameter(mm(0.6)); nc.SetViaDrill(mm(0.3))

    # Netze
    names = sorted({n for p in PARTS.values() for n in p[7].values() if n})
    nets = {}
    for n in names:
        ni = pcbnew.NETINFO_ITEM(b, n); b.Add(ni); nets[n] = ni

    # Bauteile
    for ref, (key, val, lcsc, mpn, x, y, rot, pads) in PARTS.items():
        lib, name = FP[key]
        f = pcbnew.FootprintLoad(LIB % lib, name)
        f.SetReference(ref); f.SetValue(val)
        f.SetPosition(P(x, y))
        f.SetOrientationDegrees(rot)
        if key == 'ESP':   # 0.2-mm-Waermevias der Bibliothek entfernen (JLC 2-Lagen: min. 0.3 mm)
            for pad in list(f.Pads()):
                if pad.GetNumber() == '19' and pad.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
                    f.Remove(pad)
            for pad in list(f.Pads()):
                if pad.GetNumber() == '' :
                    f.Remove(pad)
        for pad in f.Pads():
            n = pads.get(pad.GetNumber())
            if n: pad.SetNet(nets[n])
        if key in ('ESP', 'TMC'):   # eigene 0.3/0.6-mm-Vias im Exposed Pad
            ep = [p for p in f.Pads() if p.GetNumber() == {'ESP':'19','TMC':'29'}[key] and p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD][0]
            c = ep.GetPosition()
            for dx in (-1.0, 0, 1.0):
                for dy in (-1.0, 0, 1.0):
                    v = pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(c.x + mm(dx), c.y + mm(dy)))
                    v.SetWidth(mm(0.6)); v.SetDrill(mm(0.3)); v.SetNet(nets['GND']); b.Add(v)
        f.Reference().SetTextSize(pcbnew.VECTOR2I(mm(0.8), mm(0.8)))
        f.Reference().SetTextThickness(mm(0.12))
        f.Value().SetVisible(False)
        if key in ('C0603','C0805','R0603','R1206','HOLE','XH3','XH4','TERM2','USBC','K78','SMA','CP63','RJ45','HDR4','SHT40') :
            f.Reference().SetVisible(False)
        b.Add(f)

    # Umriss mit abgerundeten Ecken
    r = 2.0
    W, H = BOARD_W, BOARD_H
    segs = [((r,0),(W-r,0)), ((W,r),(W,H-r)), ((W-r,H),(r,H)), ((0,H-r),(0,r))]
    for (a, c) in segs:
        s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(P(*a)); s.SetEnd(P(*c)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1)); b.Add(s)
    import math
    k = r*(1-math.sqrt(0.5))
    for (st, md, en) in [((0,r),(k,k),(r,0)), ((W-r,0),(W-k,k),(W,r)), ((W,H-r),(W-k,H-k),(W-r,H)), ((r,H),(k,H-k),(0,H-r))]:
        s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_ARC)
        s.SetArcGeometry(P(*st), P(*md), P(*en))
        s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1)); b.Add(s)

    # Sense-Widerstaende von Hand anbinden (fest), damit der Autorouter sie nicht einsperrt
    def padpos(ref, num):
        fp = b.FindFootprintByReference(ref)
        return [p for p in fp.Pads() if p.GetNumber() == num][0].GetPosition()
    def track(pts, net, w=0.3):
        for a, c in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(b); t.SetStart(a); t.SetEnd(c); t.SetWidth(mm(w))
            t.SetLayer(pcbnew.F_Cu); t.SetNet(nets[net]); t.SetLocked(True); b.Add(t)
    V = pcbnew.VECTOR2I
    for (upin, rref, sgn) in ((('27', 'R11', -1), ('23', 'R10', +1)) if 'U2' in PARTS and PARTS['U2'][0] == 'TMC' else ()):
        a = padpos('U2', upin); r = padpos(rref, '2' if rref == 'R10' else '1')
        mid = V(r.x - mm(1.3), a.y)
        track([a, mid, V(r.x, r.y - sgn*mm(0.0))], {'27':'BRB','23':'BRA'}[upin])

    for (sref, spad, dx, dy) in globals().get('STUBS', []):
        fp = b.FindFootprintByReference(sref)
        pd = [p for p in fp.Pads() if p.GetNumber() == spad][0]
        a = pd.GetPosition(); c = V(a.x + mm(dx), a.y + mm(dy))
        t = pcbnew.PCB_TRACK(b); t.SetStart(a); t.SetEnd(c); t.SetWidth(mm(0.25))
        t.SetLayer(pcbnew.F_Cu); t.SetNet(pd.GetNet()); t.SetLocked(True); b.Add(t)

    # Keine Leiterbahnen auf der Oberseite unter dem Funkmodul
    ka = pcbnew.ZONE(b) if PARTS.get('U1', ('',))[0] == 'ESP' else None
    if ka is None: ka = pcbnew.ZONE(b); ka_skip = True
    else: ka_skip = False
    ka.SetIsRuleArea(True); ka.SetLayer(pcbnew.F_Cu)
    ka.SetDoNotAllowTracks(True); ka.SetDoNotAllowVias(False); ka.SetDoNotAllowPads(False)
    ka.SetDoNotAllowCopperPour(False); ka.SetDoNotAllowFootprints(False)
    ol = ka.Outline(); ol.NewOutline()
    ux, uy = (PARTS['U1'][4], PARTS['U1'][5]) if not ka_skip else (0, 0)
    for (x, y) in [(ux-7.9, 0.0), (ux+7.9, 0.0), (ux+7.9, uy+7.0), (ux-7.9, uy+7.0)]:
        ol.Append(mm(OX+x), mm(OY+y))
    if not ka_skip: b.Add(ka)

    # Innenausschnitte (Fraesschlitze)
    for (cx, cy, cw, ch) in globals().get('CUTOUTS', []):
        s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_RECT)
        s.SetStart(P(cx, cy)); s.SetEnd(P(cx + cw, cy + ch)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1)); b.Add(s)

    for poly in globals().get('CUTOUT_POLYS', []):
        for a, c in zip(poly, poly[1:] + poly[:1]):
            s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT)
            s.SetStart(P(*a)); s.SetEnd(P(*c)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1)); b.Add(s)

    # Beschriftung
    for (t, x, y, rot, sz) in SILK_LABELS:
        tx = pcbnew.PCB_TEXT(b); tx.SetText(t); tx.SetPosition(P(x, y))
        tx.SetLayer(pcbnew.F_SilkS); tx.SetTextSize(pcbnew.VECTOR2I(mm(sz), mm(sz)))
        tx.SetTextThickness(mm(max(0.12, sz*0.15))); tx.SetTextAngleDegrees(rot); b.Add(tx)

    # JLC-Bestellnummer-Platzhalter auf der Unterseite
    tx = pcbnew.PCB_TEXT(b); tx.SetText('JLCJLCJLCJLC'); tx.SetPosition(P(*JLC_POS))
    tx.SetLayer(pcbnew.B_SilkS); tx.SetTextSize(pcbnew.VECTOR2I(mm(1.0), mm(1.0))); tx.SetTextThickness(mm(0.15))
    tx.SetMirrored(True); b.Add(tx)
    # Bohr-/Bestueckungsursprung unten links (fuer Gerber und CPL)
    ds.SetAuxOrigin(P(0, BOARD_H))
    pcbnew.SaveBoard(out, b)
    return b

if __name__ == '__main__':
    build(sys.argv[1])
