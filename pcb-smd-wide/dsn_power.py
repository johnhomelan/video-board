s=open('vbcart.dsn').read()
i=s.index('(class kicad_default'); j=s.index('(circuit',i)
power=['+5V','"+5V"','+5V_CART','+5V_EXT']
kept=[n for n in s[i:j].split() if n not in power]
p=i; d=0
while True:
    d+=(s[p]=='(')-(s[p]==')'); p+=1
    if d==0: break
body=s[j:p]
open('vbcart.dsn','w').write(s[:i]+' '.join(kept)+'\n      '+body+'\n    (class power "+5V" +5V_CART +5V_EXT\n      '+body.replace('(width 250)','(width 500)')+s[p:])
