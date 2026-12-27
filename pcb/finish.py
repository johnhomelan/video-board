import pcbnew, csv
from pcbnew import FromMM as mm
H=100.0; W=34.0
b=pcbnew.LoadBoard('vbcart.kicad_pcb')
def sexp(text):
    import re
    tok=re.findall(r'\(|\)|"[^"]*"|[^\s()]+',text); st=[[]]
    for t in tok:
        if t=='(': st.append([])
        elif t==')': x=st.pop(); st[-1].append(x)
        else: st[-1].append(t.strip('"'))
    return st[0][0]
def find(n,k): return [x for x in n if isinstance(x,list) and x and x[0]==k]
ses=sexp(open('vbcart.ses').read().replace('(string_quote ")',''))
routes=find(ses,'routes')[0]
res=find(routes,'resolution')[0]; scale={'um':1e-3,'mm':1.0}[res[1]]/float(res[2])
P=lambda x,y: pcbnew.VECTOR2I(mm(float(x)*scale),mm(-float(y)*scale))
assert not list(b.GetTracks())
for n in find(find(routes,'network_out')[0],'net'):
    ni=b.FindNet(n[1]); assert ni,n[1]
    for w in find(n,'wire'):
        path=find(w,'path')[0]; layer={'F.Cu':pcbnew.F_Cu,'B.Cu':pcbnew.B_Cu}[path[1]]; xy=path[3:]
        for i in range(0,len(xy)-2,2):
            t=pcbnew.PCB_TRACK(b); t.SetStart(P(*xy[i:i+2])); t.SetEnd(P(*xy[i+2:i+4])); t.SetWidth(mm(float(path[2])*scale)); t.SetLayer(layer); t.SetNet(ni); b.Add(t)
    for v in find(n,'via'):
        o=pcbnew.PCB_VIA(b); o.SetPosition(P(v[2],v[3])); o.SetWidth(mm(0.6)); o.SetDrill(mm(0.3)); o.SetNet(ni); b.Add(o)
for layer in (pcbnew.F_Cu,pcbnew.B_Cu):
    z=pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(b.FindNet('GND')); o=z.Outline(); o.NewOutline()
    for p in ((-W+.4,-H+.4),(W-.4,-H+.4),(W-.4,-6.6),(-W+.4,-6.6)): o.Append(mm(p[0]),mm(p[1]))
    z.SetLocalClearance(mm(0.25)); z.SetMinThickness(mm(0.2)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); b.Add(z)
for t in b.GetTracks():
    if t.GetClass()=='PCB_TRACK' and min(t.GetStart().x,t.GetEnd().x)<mm(-27.62): t.SetWidth(mm(0.19))
for fp in b.GetFootprints():
    for p in fp.Pads():
        if p.GetNetname()=='GND' and (fp.GetReference(),p.GetNumber()) in (('J2','39'),('J3','2'),('R5','2'),('U2','7'),('C3','2'),('C1','2'),('C2','2'),('C4','2'),('C5','2'),('C6','2'),('R7','2'),('U3','7')): p.SetZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard('vbcart.kicad_pcb',b)
pcbnew.WriteDRCReport(b,'drc.txt',pcbnew.EDA_UNITS_MILLIMETRES,True)
# netlist comparison
want={}
for row in list(csv.reader(open('../logic/netlist.csv')))[1:]:
    for c in row[1].split():
        r,p=c.split('.',1); want[(r,p)]=row[0]
J2=open('build.py').read().split('J2=[')[1].split(']')[0].replace("'","").replace('\n','').replace(' ','').split(',')
got={}
for f in b.GetFootprints():
    for p in f.Pads():
        r=f.GetReference(); n=p.GetNumber()
        if r=='J2': n=J2[int(n)-1]
        if r=='Q1': n={'1':'S','2':'G','3':'D'}[n]
        got[(r,n)]=p.GetNetname()
bad=[(k,v,got.get(k)) for k,v in want.items() if got.get(k)!=v]
print('netlist pins',len(want),'mismatches',bad)
t=b.GetTracks(); print('track items',len(t))
