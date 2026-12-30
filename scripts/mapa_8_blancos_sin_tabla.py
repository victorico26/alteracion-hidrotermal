"""Mapa 4:5 de LinkedIn con los 8 blancos rotulados, sin tabla. Uso igual a mapa_geologico.py (debe estar al lado)."""
import os
s=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'mapa_geologico.py')).read()
def R(a,b):
    global s
    assert s.count(a)==1,a;s=s.replace(a,b)
R('completo();linkedin()','linkedin()')
R("for i,o in((4,(-66,26)),(7,(66,24)),(8,(70,-14))):","for i,o in((1,(46,12)),(2,(-40,34)),(3,(46,22)),(4,(-70,12)),(5,(38,-34)),(6,(-54,20)),(7,(66,24)),(8,(70,-14))):")
R("etiqueta(ax,i,(q.x,q.y),o,17)","etiqueta(ax,i,(q.x,q.y),o,17 if i in ROB else 13)")
R("    T(.04,.146,","    for yy,fc,t in((.272,INK,'3 sensores'),(.253,'white','2 sensores')):\n        T(.823,yy,'B',10,va='center',ha='left',weight='bold',color='white' if fc==INK else INK,bbox=dict(boxstyle='round,pad=.25',fc=fc,ec=INK,lw=.8));T(.85,yy,t,12,va='center')\n    T(.82,.29,'Blancos',12,weight='bold',va='center')\n    T(.04,.146,")
R("(.82,.318,","(.82,.324,");R("linespacing=1.5,family","linespacing=1.3,family")
R("linkedin_mapa_4x5.png","linkedin_mapa_8_blancos.png")
exec(s)
