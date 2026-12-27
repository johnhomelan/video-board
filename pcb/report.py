import re
from collections import Counter
bl=re.split(r'\n(?=\[)',open('drc.txt').read())[1:]
print(Counter((x.split(']')[0][1:],'of J1' in x) for x in bl))
for x in bl:
    if not x.startswith('[lib_') and 'of J1' not in x: print(x[:330])
import pcbnew
b=pcbnew.LoadBoard('vbcart.kicad_pcb')
print('SMD pads outside edge connector:',[f.GetReference() for f in b.GetFootprints() if f.GetReference()!='J1' and any(p.GetAttribute()==pcbnew.PAD_ATTRIB_SMD for p in f.Pads())])
