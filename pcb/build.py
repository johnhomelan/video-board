import pcbnew, csv, sys
from pcbnew import FromMM as mm, VECTOR2I
L='/usr/share/kicad/footprints/'
SMALL=True
H=100.0; W=28.25
nets={}
for row in list(csv.reader(open('../logic/netlist.csv')))[1:]:
    nets[row[0]]=[tuple(c.split('.',1)) for c in row[1].split()]
for i in range(1,7): nets['+5V'].append((f'C{i}','1')); nets['GND'].append((f'C{i}','2'))
J2=['A8','A13','A12','A10','D3','A11','A9','D7','D6','D5','D4','A7','A6','A5','A4','A3','A2','A1','A0','D0','D2','D1',
    'nCS','nWE','nOE','nIRQ','5V','GND','GND2','R2','R1','R0','G2','G1','G0','B2','B1','B0','HS','VS']
assert len(J2)==40
pinmap={}
for net,p in nets.items():
    for ref,pin in p: pinmap[(ref,pin)]=net
pinmap[('J2','GND2')]='GND'
for p in ('5','6','7','8','10','0'): pinmap[('J4',p)]='GND'
b=pcbnew.BOARD(); ni={}
def net(n):
    if n not in ni: ni[n]=pcbnew.NETINFO_ITEM(b,n); b.Add(ni[n])
    return ni[n]
used=set()
def place(ref,lib,name,x,y,rot=0,val='',pins=None,center=True,libdir=None):
    f=pcbnew.FootprintLoad(libdir or L+lib+'.pretty',name); assert f,name
    f.SetReference(ref); f.SetValue(val); b.Add(f)
    f.SetOrientationDegrees(rot); f.SetPosition(VECTOR2I(0,0))
    if center:
        bb=None
        for p in f.Pads():
            r=p.GetBoundingBox()
            if bb is None: bb=r
            else: bb.Merge(r)
        c=bb.GetCenter(); f.SetPosition(VECTOR2I(mm(x)-c.x,mm(y)-c.y))
    else: f.SetPosition(VECTOR2I(mm(x),mm(y)))
    for p in f.Pads():
        num=p.GetNumber(); key=pins(num) if pins else num
        if (ref,key) in pinmap: p.SetNet(net(pinmap[(ref,key)])); used.add((ref,key))
    f.Value().SetVisible(False)
    return f
j1=place('J1',None,'acorn_electron_cartridge_edge_connector',0,0,center=False,libdir='acorn.pretty')
for g in list(j1.GraphicalItems()): j1.Remove(g)
j1.Reference().SetVisible(False)
for p in j1.Pads():   # PCBWay: fingers >=1mm from bottom edge, ~1mm from sides
    c=p.GetPosition(); p.SetSize(VECTOR2I(mm(1.15),mm(10.0))); p.SetPosition(VECTOR2I(c.x,mm(-0.5))); p.SetPos0(VECTOR2I(c.x,mm(-0.5)))
RES=('Resistor_THT','R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal')
CAP=('Capacitor_THT','C_Disc_D5.0mm_W2.5mm_P5.00mm')
def res(r,x,y,v):
    f=place(r,*RES,x,y,90,v)
    q=f.Reference(); q.SetPosition(VECTOR2I(mm(x),mm(y+6.1))); q.SetTextAngle(pcbnew.EDA_ANGLE(0,pcbnew.DEGREES_T)); q.SetKeepUpright(True); q.SetTextSize(VECTOR2I(mm(0.8),mm(0.8))); q.SetTextThickness(mm(0.15))
    t=f.Value(); t.SetVisible(True); t.SetLayer(pcbnew.F_SilkS); t.SetPosition(VECTOR2I(mm(x),mm(y))); t.SetTextAngle(pcbnew.EDA_ANGLE(90,pcbnew.DEGREES_T)); t.SetTextSize(VECTOR2I(mm(0.85),mm(0.85))); t.SetTextThickness(mm(0.15))
PH='Connector_PinHeader_2.54mm'
def hdr(r,n,x,y,v,rot=90,**k): return place(r,PH,f'PinHeader_{n}_P2.54mm_Vertical',x,y,rot,v,**k)
J2FP=('Package_DIP','DIP-40_W15.24mm')   # VideoBeast module: castellated pads in a DIP-40 layout (0.1in pitch, 0.6in rows)
# two upright DIPs side by side: flash socket left, VideoBeast module right, other parts between them and below
place('U4','Package_DIP','DIP-32_W15.24mm_Socket',-18.5,-61,180,'SST39SF010A')
place('J2',*J2FP,18.5,-65.5,0,'VideoBeast',pins=lambda n:J2[int(n)-1])
for r,x,v in (('U1',-18,'74HCT04'),('U2',0,'74HCT08'),('U3',18,'74HCT00')): place(r,'Package_DIP','DIP-14_W7.62mm_Socket',x,-16,0,v)
for r,x in (('C1',-22),('C2',-8),('C3',6.5)): place(r,*CAP,x,-31.5,0,'100n')
for r,x in (('R1',-17),('R2',-13.5),('R3',-2.5),('R4',1)): res(r,x,-31.5,'10k')
place('Q1','Package_TO_SOT_THT','TO-92_Inline_Wide',13,-31.5,0,'2N7000',pins=lambda n:{'1':'S','2':'G','3':'D'}[n])
place('C6','Capacitor_THT','CP_Radial_D5.0mm_P2.00mm',20,-31.5,0,'10u')
res('R8',25.5,-31.5,'10k')
for r,n,x in (('JP1','1x03',-8.5),('JP2','1x03',-5.1),('JP3','1x03',-1.7),('JP4','1x02',1.7),('JP5','1x02',5.1),('JP7','1x03',8.5)): hdr(r,n,x,-45,r,rot=0)
hdr('JP6','2x03',-4.5,-55,'JP6')
for r,y in (('R5',-52),('R6',-55),('R7',-58)): place(r,*RES,3.5,y,0,'10k')
vals=['499','1k','2k']*3+['100','100']
for i,v in enumerate(vals): res(f'R{9+i}',-8.5+(i%6)*3.4,-66 if i<6 else -75.5,v)
hdr('J3','1x02',-8.5,-86,'EXT 5V')
place('C4',*CAP,-1.5,-86,0,'100n'); place('C5',*CAP,6,-86,0,'100n')
place('J4','Connector_Dsub','DSUB-15-HD_Female_Horizontal_P2.29x1.98mm_EdgePinOffset3.03mm_Housed_MountingHolesOffset4.94mm',-11,-H+6.99,180,'VGA',center=False)
missing=[k for k in pinmap if k not in used and k[0]!='J1']
missing+= [k for k in pinmap if k[0]=='J1' and k not in used]
assert not missing,missing
def seg(a,c,layer=pcbnew.Edge_Cuts,w=0.1):
    s=pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(VECTOR2I(mm(a[0]),mm(a[1]))); s.SetEnd(VECTOR2I(mm(c[0]),mm(c[1]))); s.SetLayer(layer); s.SetWidth(mm(w)); b.Add(s)
pts=[(-W,-H),(W,-H),(W,4.5),(W-1,5.5),(-W+1,5.5),(-W,4.5)]
for i in range(len(pts)): seg(pts[i],pts[(i+1)%len(pts)])
def text(t,x,y,s=1.0,layer=pcbnew.F_SilkS,mirror=False):
    o=pcbnew.PCB_TEXT(b); o.SetText(t); o.SetPosition(VECTOR2I(mm(x),mm(y))); o.SetTextSize(VECTOR2I(mm(s),mm(s))); o.SetTextThickness(mm(s*0.15)); o.SetLayer(layer); o.SetMirrored(mirror); b.Add(o)
text('VideoBeast Acorn cartridge rev C SMD wide, DIP-40 module - UNTESTED',0,-18,1.0,pcbnew.B_SilkS,True)
text('SMD parts on front; sockets and headers through-hole',0,-21,0.8,pcbnew.B_SilkS,True)
text('A1',-26.5,-7.2,0.8); text('A22',26,-7.2,0.8)
def keepout(layers):
    z=pcbnew.ZONE(b); z.SetIsRuleArea(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowCopperPour(True); z.SetDoNotAllowTracks(False); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    ls=pcbnew.LSET(); ls.AddLayer(pcbnew.F_Cu); ls.AddLayer(pcbnew.B_Cu); z.SetLayerSet(ls)
    o=z.Outline(); o.NewOutline()
    for p in ((-W,-6.55),(W,-6.55),(W,5.5),(-W,5.5)): o.Append(mm(p[0]),mm(p[1]))
    b.Add(z)
keepout(None)
# keep tracks 0.9mm off the side and top edges (PCBWay 0.5mm copper to edge, with margin for track width)
for pts in (((-W,-H),(-W+0.9,-H),(-W+0.9,-6.6),(-W,-6.6)),((W-0.9,-H),(W,-H),(W,-6.6),(W-0.9,-6.6)),((-W,-H),(W,-H),(W,-H+0.9),(-W,-H+0.9))):
    z=pcbnew.ZONE(b); z.SetIsRuleArea(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowCopperPour(False); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    ls=pcbnew.LSET(); ls.AddLayer(pcbnew.F_Cu); ls.AddLayer(pcbnew.B_Cu); z.SetLayerSet(ls); o=z.Outline(); o.NewOutline()
    for p in pts: o.Append(mm(p[0]),mm(p[1]))
    b.Add(z)
# no tracks passing between fingers: rule areas in every gap and beyond the end fingers
xs=[-26.67+2.54*i for i in range(22)]
FW=27.6
gaps=[(-FW,xs[0]-0.7)]+[(x+0.7,x+1.84) for x in xs[:-1]]+[(xs[-1]+0.7,FW)]
for x0,x1 in gaps:
    z=pcbnew.ZONE(b); z.SetIsRuleArea(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowCopperPour(True); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    ls=pcbnew.LSET(); ls.AddLayer(pcbnew.F_Cu); ls.AddLayer(pcbnew.B_Cu); z.SetLayerSet(ls); o=z.Outline(); o.NewOutline()
    for p in ((x0,-5.3),(x1,-5.3),(x1,5.5),(x0,5.5)): o.Append(mm(p[0]),mm(p[1]))
    b.Add(z)
ds=b.GetDesignSettings(); nc=ds.m_NetSettings.m_DefaultNetClass
nc.SetTrackWidth(mm(0.25)); nc.SetClearance(mm(0.2)); nc.SetViaDiameter(mm(0.6)); nc.SetViaDrill(mm(0.3))
# continuous mask opening over the fingers, both sides
for layer in (pcbnew.F_Mask,pcbnew.B_Mask):
    r=pcbnew.PCB_SHAPE(b); r.SetShape(pcbnew.SHAPE_T_RECT); r.SetStart(VECTOR2I(mm(-FW),mm(-5.55))); r.SetEnd(VECTOR2I(mm(FW),mm(5.5))); r.SetFilled(True); r.SetWidth(0); r.SetLayer(layer); b.Add(r)
# silkscreen strokes >= 0.15mm
for f in b.GetFootprints():
    for g in list(f.GraphicalItems())+[f.Reference(),f.Value()]:
        if g.GetLayer() in (pcbnew.F_SilkS,pcbnew.B_SilkS):
            if hasattr(g,'GetTextThickness'): g.SetTextThickness(max(g.GetTextThickness(),mm(0.15)))
            else: g.SetWidth(max(g.GetWidth(),mm(0.15)))
for g in b.GetDrawings():
    if g.GetClass()=='PCB_TEXT': g.SetTextThickness(max(g.GetTextThickness(),mm(0.15)))
for f in b.GetFootprints():
    if f.GetReference()=='J2': f.Reference().SetPosition(VECTOR2I(mm(33),mm(-62.8)))
b.GetDesignSettings().m_SolderMaskExpansion=mm(0.05)
pcbnew.SaveBoard('vbcart.kicad_pcb',b)
assert pcbnew.ExportSpecctraDSN(b,'vbcart.dsn')
