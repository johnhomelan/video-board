import csv, itertools
# net -> list of (ref,pin)
N={}
def n(net,*p): N.setdefault(net,[]).extend(p)
def J(p): return ('J1',p)   # cartridge edge, side+pin
n('+5V_CART',J('A1'),('JP7','1')); n('+5V_EXT',('J3','1'),('JP7','3'))
n('+5V',('JP7','2'),('U1','14'),('U2','14'),('U3','14'),('U4','32'),('J2','5V'),('R1','1'),('R2','1'),('R3','1'),('R4','1'))
n('GND',J('A22'),J('B22'),('J3','2'),('U1','7'),('U2','7'),('U3','7'),('U4','16'),('J2','GND'),('U1','13'),('Q1','S'),('J4','5'),('J4','6'),('J4','7'),('J4','8'),('J4','10'))
# flash: pin numbers of SST39SF010A DIP32
fa={0:12,1:11,2:10,3:9,4:8,5:7,6:6,7:5,8:27,9:26,10:23,11:25,12:4,13:28}
aj={0:'B18',1:'B17',2:'B16',3:'B15',4:'B14',5:'B13',6:'B12',7:'B11',8:'A5',9:'B5',10:'B2',11:'B4',12:'A7',13:'A6'}
for i in range(14): n(f'A{i}',J(aj[i]),('J2',f'A{i}'),('U4',str(fa[i])))
dj={0:'B19',1:'B21',2:'B20',3:'B3',4:'B9',5:'B8',6:'B7',7:'B6'}
df={0:13,1:14,2:15,3:17,4:18,5:19,6:20,7:21}
for i in range(8): n(f'D{i}',J(dj[i]),('J2',f'D{i}'),('U4',str(df[i])))
for k,(pin,jp) in enumerate([(29,'1'),(3,'3'),(2,'5')]):
    n(f'FA{14+k}',('U4',str(pin)),('JP6',str(2*k+1)),(f'R{5+k}','1')); n('GND',(f'R{5+k}','2'),)
    n('+5V',('JP6',str(2*k+2)))
n('nOE_H',J('A2'),('U1','1'))
n('CSRW',J('A4'),('JP1','1'),('JP2','3'))
n('RNW_RDY',J('A11'),('JP2','1'))
n('PH12',J('A8'),('U1','3'),('JP3','1'))
n('ROMQA',J('A16'),('U1','9'),('U2','2'))
n('nIRQ',J('A13'),('JP4','2')); n('IRQ_D',('Q1','D'),('JP4','1'))
n('OEH',('U1','2'),('JP1','3'),('U2','13'))
n('nPH12',('U1','4'),('JP3','3'))
n('PHI',('JP3','2'),('U3','1'),('U3','4'),('U3','9'),('U3','12'))
n('SELH',('JP1','2'),('U2','1'),('U2','4'),('U2','9'))
n('RW',('JP2','2'),('U1','5'),('U2','12'))
n('nRW',('U1','6'),('U2','10')); n('nQA',('U1','8'),('U2','5'))
n('Q_VB',('U2','3'),('U3','2')); n('Q_FL',('U2','6'),('U3','5')); n('Q_WR',('U2','8'),('U3','10')); n('Q_RD',('U2','11'),('U3','13'))
n('nCS_VB',('U3','3'),('J2','nCS'),('R2','2')); n('nCS_FL',('U3','6'),('U4','22'),('R3','2'))
n('nWE',('U3','8'),('J2','nWE'),('JP5','1'),('R4','2')); n('nOE',('U3','11'),('J2','nOE'),('U4','24'))
n('FL_nWE',('JP5','2'),('U4','31'),('R8','2')); n('+5V',('R8','1'))
n('VB_nIRQ',('J2','nIRQ'),('U1','11'),('R1','2')); n('IRQ_G',('U1','10'),('Q1','G'))
# video: VideoBeast digital outputs to VGA (J4 = DE-15)
r=9
for c,vp in (('R','1'),('G','2'),('B','3')):
    for bit,val in ((2,'499'),(1,'1k'),(0,'2k')):
        n(f'V{c}{bit}',('J2',f'{c}{bit}'),(f'R{r}','1')); n(f'VGA_{c}',(f'R{r}','2')); r+=1
    n(f'VGA_{c}',('J4',vp))
for s,p in (('HS','13'),('VS','14')):
    n(f'V{s}',('J2',s),(f'R{r}','1')); n(f'VGA_{s}',(f'R{r}','2'),('J4',p)); r+=1

# checks: no pin on two nets
seen={}
for net,p in N.items():
    for x in p:
        assert x not in seen,(x,net,seen[x]); seen[x]=net
    assert len(p)>1,net
with open('netlist.csv','w') as f:
    w=csv.writer(f); w.writerow(['net','connections'])
    for net,p in N.items(): w.writerow([net,' '.join(f'{a}.{b}' for a,b in p)])

# simulate decode from the netlist itself
gates={'U1':('inv',[(1,2),(3,4),(5,6),(9,8),(11,10),(13,12)]),'U2':('and',[(1,2,3),(4,5,6),(9,10,8),(12,13,11)]),'U3':('nand',[(1,2,3),(4,5,6),(9,10,8),(12,13,11)])}
def sim(machine,inv_phi,inp):
    v=dict(inp,GND=0,VB_nIRQ=1)
    link=[('SELH','CSRW' if machine=='M' else 'OEH'),('RW','RNW_RDY' if machine=='M' else 'CSRW'),('PHI','nPH12' if inv_phi else 'PH12')]
    for _ in range(6):
        for d,s in link:
            if s in v: v[d]=v[s]
        for u,(t,gs) in gates.items():
            for g in gs:
                i=[seen.get((u,str(p))) for p in g[:-1]]; o=seen.get((u,str(g[-1])))
                if o and all(k in v for k in i):
                    a=[v[k] for k in i]
                    v[o]= 1-a[0] if t=='inv' else (int(all(a)) if t=='and' else 1-int(all(a)))
    return v
cnt=0
for m in 'ME':
  for ip in (0,1):
    for noe,csrw,rnw,ph,qa in itertools.product((0,1),repeat=5):
        v=sim(m,ip,dict(nOE_H=noe,CSRW=csrw,RNW_RDY=rnw,PH12=ph,ROMQA=qa))
        phi=ph^ip; sel=csrw if m=='M' else 1-noe; rw=rnw if m=='M' else csrw
        assert (v['nCS_VB']==0)==bool(phi and sel and qa)
        assert (v['nCS_FL']==0)==bool(phi and sel and not qa)
        assert (v['nWE']==0)==bool(phi and sel and not rw)
        assert (v['nOE']==0)==bool(phi and rw and not noe)
        assert v['nWE'] or v['nOE']
        assert v['IRQ_G']==0
        cnt+=1
print('decode ok',cnt,'cases;',len(N),'nets')
r=1/(1/499+1/1000+1/2000); print(r, 3.3*75/(75+r), 3*3.3/(75+r)*1000)
