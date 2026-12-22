import re, pcbnew
def tokenize(s):
    return re.findall(r'\(|\)|"[^"]*"|[^\s()]+', s)
def parse(tokens):
    stack=[[]]
    for t in tokens:
        if t=='(':
            stack.append([])
        elif t==')':
            x=stack.pop(); stack[-1].append(x)
        else:
            stack[-1].append(t.strip('"'))
    return stack[0][0]
def find(node, key):
    for c in node:
        if isinstance(c, list) and c and c[0]==key: yield c
def import_ses(board, path):
    tree = parse(tokenize(open(path).read()))
    routes = next(find(tree, 'routes'))
    res = next(find(routes, 'resolution'))
    scale = {'um':1000,'mm':1000000,'mil':25400}[res[1]] / float(res[2])   # nm per unit
    net_out = next(find(routes, 'network_out'))
    layers = {'F.Cu': pcbnew.F_Cu, 'B.Cu': pcbnew.B_Cu}
    nt = 0; nv = 0
    existing = {(v.GetPosition().x, v.GetPosition().y) for v in board.GetTracks() if isinstance(v, pcbnew.PCB_VIA)}
    for net in find(net_out, 'net'):
        ni = board.FindNet(net[1])
        for w in find(net, 'wire'):
            for p in find(w, 'path'):
                layer = layers[p[1]]; width = int(float(p[2]) * scale)
                pts = [(int(float(p[i])*scale), int(-float(p[i+1])*scale)) for i in range(3, len(p)-1, 2)]
                for a, c in zip(pts, pts[1:]):
                    t = pcbnew.PCB_TRACK(board)
                    t.SetStart(pcbnew.VECTOR2I(*a)); t.SetEnd(pcbnew.VECTOR2I(*c))
                    t.SetWidth(width); t.SetLayer(layer); t.SetNet(ni); board.Add(t); nt += 1
        for v in find(net, 'via'):
            m = re.search(r'_(\d+):(\d+)_um', v[1])
            dia, drill = int(m.group(1))*1000, int(m.group(2))*1000
            pos = (int(round(float(v[2])*scale)), int(round(-float(v[3])*scale)))
            if any(abs(pos[0]-e[0]) < 2000 and abs(pos[1]-e[1]) < 2000 for e in existing):
                continue
            via = pcbnew.PCB_VIA(board)
            via.SetPosition(pcbnew.VECTOR2I(*pos))
            via.SetWidth(dia); via.SetDrill(drill); via.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
            via.SetNet(ni); board.Add(via); nv += 1
    return nt, nv
