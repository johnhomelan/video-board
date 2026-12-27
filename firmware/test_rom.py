from py65.devices.mpu6502 import MPU
class Mem:
    def __init__(s,rom,latch,own,fault=None):
        s.ram=bytearray(65536); s.banks={own:bytearray(rom),own|1:bytearray((i*7)&255 for i in range(16384))}
        s.bank=own; s.latch=latch; s.fault=fault; s.writes=[]
    def off(s,a):
        o=a-0x8000
        if s.fault is not None: o&=~(1<<s.fault)
        return o
    def __getitem__(s,a):
        if isinstance(a,slice): return [s[i] for i in range(*a.indices(65536))]
        if 0x8000<=a<0xC000:
            b=s.banks.get(s.bank)
            if b is None: return 0xFF
            return b[s.off(a) if s.bank&1 else a-0x8000]
        return s.ram[a]
    def __setitem__(s,a,v):
        if a==s.latch: s.bank=v&15; s.writes.append(v&15)
        elif 0x8000<=a<0xC000:
            if s.bank&1 and s.bank in s.banks: s.banks[s.bank][s.off(a)]=v
        else: s.ram[a]=v
    def __len__(s): return 65536
def run(file,latch,own,cmd=b'vbeast\r',fault=None):
    m=Mem(open(file,'rb').read(),latch,own,fault); before=bytes(m.banks[own|1])
    m.ram[0xF4]=own; m.ram[0x2000:0x2000+len(cmd)]=cmd; m.ram[0xF2]=0; m.ram[0xF3]=0x20
    c=MPU(memory=m,pc=0x8003); c.a=4; c.x=own; c.y=0; c.sp=0xFD
    m.ram[0x1FE]=0xFF; m.ram[0x1FF]=0x2F   # return to $3000
    out=''
    for _ in range(20000):
        if c.pc==0x3000: break
        if c.pc==0xFFE3:
            out+=chr(c.a); lo=m.ram[0x101+c.sp]; hi=m.ram[0x102+c.sp]; c.sp+=2; c.pc=(hi<<8|lo)+1; continue
        c.step()
    assert c.pc==0x3000 and m.bank==own and m.ram[0xF4]==own
    after=bytes(m.banks[own|1]); diff=[i for i in range(16384) if before[i]!=after[i]]
    return c.a,c.x,c.y,out.strip(),diff
for f,l in (('vbrom_master.rom',0xFE30),('vbrom_electron.rom',0xFE05)):
    for own in (0,2):
        r=run(f,l,own); print(f,own,r); assert r[0]==0 and r[1]==own and 'OK' in r[3] and set(r[4])<={0x3FFE}
        for bit in range(14):
            r=run(f,l,own,fault=bit); assert 'FAIL' in r[3],bit
        r=run(f,l,own,b'help\r'); assert r[0]==4 and r[3]==''
print('ROM tests pass')
