import pcbnew, re, math
from pcbnew import ToMM
b=pcbnew.LoadBoard('vbcart.kicad_pcb')
tr=[t for t in b.GetTracks() if t.GetClass()=='PCB_TRACK']; via=[t for t in b.GetTracks() if t.GetClass()=='PCB_VIA']
print('track widths',sorted({round(ToMM(t.GetWidth()),3) for t in tr}))
print('via dia/drill',{(ToMM(v.GetWidth()),ToMM(v.GetDrillValue())) for v in via})
pads=[(f.GetReference(),p) for f in b.GetFootprints() for p in f.Pads()]
th=[(r,p) for r,p in pads if p.HasHole()]
ring=min((min(ToMM(p.GetSize().x-p.GetDrillSize().x),ToMM(p.GetSize().y-p.GetDrillSize().y))/2,r,p.GetNumber()) for r,p in th); print('min pad annular ring',ring)
d=open('gerbers/vbcart.drl').read(); print(re.findall(r'^T\d+C[\d.]+',d,re.M))
holes=[(ToMM(p.GetPosition().x),ToMM(p.GetPosition().y),ToMM(max(p.GetDrillSize().x,p.GetDrillSize().y))/2,r,p.GetNetname()) for r,p in th]+[(ToMM(v.GetPosition().x),ToMM(v.GetPosition().y),ToMM(v.GetDrillValue())/2,'via',v.GetNetname()) for v in via]
hh=min((math.dist(a[:2],c[:2])-a[2]-c[2],a[3],c[3]) for i,a in enumerate(holes) for c in holes[i+1:]); print('min hole wall to hole wall',hh)
ft=-5.5  # top of fingers
near=[]
for x,y,r,ref,n in holes: near.append((ft-(y+r),ref,x,y))
print('closest hole edge to finger tops',min(near))
vp=min((ft-(ToMM(v.GetPosition().y)+0.3),ToMM(v.GetPosition().x),ToMM(v.GetPosition().y)) for v in via); print('closest via copper to fingers',vp,'vias within 1mm',sum(ft-(ToMM(v.GetPosition().y)+0.3)<1 for v in via))
pp=min((ft-ToMM(p.GetBoundingBox().GetBottom()),r,p.GetNumber()) for r,p in th); print('closest TH pad to fingers',pp)
J1=[p for r,p in pads if r=='J1']; bb=[p.GetBoundingBox() for p in J1]
print('finger y',ToMM(min(x.GetTop() for x in bb)),ToMM(max(x.GetBottom() for x in bb)),'length',ToMM(bb[0].GetHeight()),'width',ToMM(bb[0].GetWidth()),'x',ToMM(min(x.GetLeft() for x in bb)),ToMM(max(x.GetRight() for x in bb)))
bx=b.GetBoardEdgesBoundingBox(); print('board',ToMM(bx.GetWidth()),ToMM(bx.GetHeight()))
# mask openings on fingers: individual flashes
for fn in ('gerbers/vbcart-F_Mask.gts',):
    s=open(fn).read(); print(re.findall(r'%ADD\d+[^*]*\*%',s)[:12])
txt=[]
for f in b.GetFootprints():
    for g in list(f.GraphicalItems())+[f.Reference(),f.Value()]:
        if hasattr(g,'GetTextHeight') and g.GetLayer() in (pcbnew.F_SilkS,pcbnew.B_SilkS) and g.IsVisible(): txt.append((ToMM(g.GetTextHeight()),ToMM(g.GetTextThickness())))
for g in b.GetDrawings():
    if g.GetClass()=='PCB_TEXT': txt.append((ToMM(g.GetTextHeight()),ToMM(g.GetTextThickness())))
print('silk text (h,thick)',sorted(set(txt)))
lw=[ToMM(g.GetWidth()) for f in b.GetFootprints() for g in f.GraphicalItems() if g.GetClass()=='PCB_SHAPE' or g.GetClass()=='MGRAPHIC' if g.GetLayer() in (pcbnew.F_SilkS,pcbnew.B_SilkS)]
print('min silk line',min(lw) if lw else None)
print('mask margin',ToMM(b.GetDesignSettings().m_SolderMaskExpansion),'min web setting',ToMM(b.GetDesignSettings().m_SolderMaskMinWidth))
