import pcbnew, csv, sys
from pcbnew import FromMM as mm, VECTOR2I
L='/usr/share/kicad/footprints/'
SMALL=True
H=64.0; W=42.425
nets={}
for row in list(csv.reader(open('../netlist.csv')))[1:]:
    nets[row[0]]=[tuple(c.split('.',1)) for c in row[1].split()]
for i in range(1,7): nets['+5V'].append((f'C{i}','1')); nets['GND'].append((f'C{i}','2'))
J2=['A0','A1','A2','A3','A4','A5','A6','A7','A8','A9','A10','A11','A12','A13','nOE','nWE','nCS','D7','D6','D5',
    'D4','D3','D2','D1','D0','nIRQ','VS','HS','B2','B1','B0','G2','G1','G0','R2','R1','R0','PCLK','GND','5V']
assert len(J2)==40
pinmap={}
for net,p in nets.items():
    for ref,pin in p: pinmap[(ref,pin)]=net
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
RES=('Resistor_SMD','R_0603_1608Metric')
CAP=('Capacitor_SMD','C_0805_2012Metric')
def res(r,x,y,v):
    f=place(r,*RES,x,y,90,v)
    q=f.Reference(); q.SetTextSize(VECTOR2I(mm(0.8),mm(0.8))); q.SetTextThickness(mm(0.15))
PH='Connector_PinHeader_2.54mm'
def hdr(r,n,x,y,v,rot=90,**k): return place(r,PH,f'PinHeader_{n}_P2.54mm_Vertical',x,y,rot,v,**k)
J2FP=('Package_DIP','DIP-40_W25.4mm')   # VideoBeast v1.1: 2 rows of 20 pads, 0.1in pitch, rows 1.0in apart (plus 9 optional pads on the top edge, not used)
# flash socket upright at left, VideoBeast module upright at right, logic and small parts between
place('U4','Package_DIP','DIP-32_W15.24mm_Socket',-33,-30.5,0,'SST39SF010A')
MX,MY=27.8,-34.5
place('J2',*J2FP,MX,MY,0,'VideoBeast',pins=lambda n:J2[int(n)-1])
for r,x,v in (('U1',-19,'74HCT04'),('U2',-6.5,'74HCT08'),('U3',6,'74HCT00')): place(r,'Package_SO','SOIC-14_3.9x8.7mm_P1.27mm',x,-12.5,90,v)
for r,x in (('C1',-21),('C2',-7),('C3',7)): place(r,*CAP,x,-19.5,0,'100n')
for r,x in (('R1',-16.5),('R2',-13.5),('R3',-2.5),('R4',0.5)): res(r,x,-19.5,'10k')
place('C4',*CAP,-22.8,-30.5,90,'100n'); res('R8',-22.8,-35.5,'10k')
for r,n,x in (('JP1','1x03',-20),('JP2','1x03',-11),('JP3','1x03',-2),('JP4','1x02',5.5),('JP5','1x02',10.9)): hdr(r,n,x,-26,r)
hdr('JP6','2x03',-17.2,-33,'JP6'); hdr('JP7','1x03',-9.5,-33,'JP7')
for r,x in (('R5',-3),('R6',-0.5),('R7',2)): res(r,x,-33,'10k')
place('Q1','Package_TO_SOT_SMD','SOT-23',7,-33,0,'2N7002',pins=lambda n:{'1':'G','2':'S','3':'D'}[n])
place('C6',*CAP,11,-33,0,'10u')
hdr('J3','1x02',-18,-40,'EXT 5V'); place('C5',*CAP,-11,-40,0,'100n')
vals=['499','1k','2k']*3+['100','100']
for i,v in enumerate(vals): res(f'R{9+i}',-22+i*3.3,-47,v)
# outline of the module body (pads bounding box plus 1.4mm, including the unused top pad row) so nothing tall is put under it
def silk_rect(x0,y0,x1,y1):
    for a_,b_ in (((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0))): seg(a_,b_,pcbnew.F_SilkS,0.15)
place('J4','Connector_Dsub','DSUB-15-HD_Female_Horizontal_P2.29x1.98mm_EdgePinOffset3.03mm_Housed_MountingHolesOffset4.94mm',-8.0,-H+6.99,180,'VGA',center=False)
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
silk_rect(MX-14.1,MY-24.13-3.94,MX+14.1,MY+24.13+1.4)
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
