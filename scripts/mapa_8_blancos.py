"""Imagen 4:5 con los 8 blancos rotulados y que sensores coinciden en cada uno.
Uso: python mapa_8_blancos.py, despues de los pasos 1 a 5 (necesita mapa_geologico.py al lado)."""
import os
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'mapa_geologico.py')).read()
exec(src.replace('completo();linkedin()',''))
F=plt.figure(figsize=(10.8,13.5),facecolor='white');T=lambda x,y,s,z,**k:F.text(x,y,s,fontsize=z,color=k.pop('color',INK),**k)
T(.04,.959,'Los 8 blancos y qué satélites los ven',27,weight='bold')
T(.04,.936,'California-Vetas, Santander (Colombia). En oscuro, los tres que coinciden en los tres satélites.',13.2,color='#44505b')
ax=F.add_axes([.04,.421,.92,.503]);geologia(ax);puntos(ax,15,.25);lugares(ax,15)
X0,Y0=725000,807000;w=18450;ax.set_xlim(X0,X0+w);ax.set_ylim(Y0,Y0+w*(.503*13.5)/(.92*10.8));ax.set_xticks([]);ax.set_yticks([]);ax.set_xlabel('');ax.set_ylabel('')
for i,g in zip(bl.id,bl.geometry):
    ax.plot(*zip(*[(g.centroid.x+r*np.cos(t),g.centroid.y+r*np.sin(t)) for r in [max(170,np.hypot(g.bounds[2]-g.bounds[0],g.bounds[3]-g.bounds[1])/2+90)] for t in np.linspace(0,2*np.pi,60)]),color='black',lw=2.6 if i in ROB else 1.3,zorder=7)
O={1:(52,-22),2:(-52,34),3:(66,26),4:(-84,16),5:(56,-44),6:(-62,34),7:(84,34),8:(84,-26)}
for i,g in zip(bl.id,bl.geometry):etiqueta(ax,i,(g.centroid.x,g.centroid.y),O[i],20 if i in ROB else 14.5)
ax.annotate('Falla La Baja-Angostura',(728900,814380),xytext=(34,-30),textcoords='offset points',fontsize=13,weight='semibold',rotation=37,ha='center',va='center',zorder=9,path_effects=sh())
escala(ax,X0+600,Y0+450,12,h=150,pasos=((0,2),(2,4)));norte(ax,X0+w-900,Y0+9700,16)
l=[Line2D([],[],ls='',marker=m,mfc=c,mec='#5b4636' if m=='D' else INK,ms=9,label=t) for m,c,t in(('s',PROP,'Propilítica'),('s',FIL,'Fílica'),('s',ARG,'Argílica (ASTER)'),('o',ARG,'Caolinita (PRISMA)'),('o',DIC,'Dickita (PRISMA)'),('D','white','Arcillas (Sentinel-2)'))]
F.legend(handles=l,loc='upper left',bbox_to_anchor=(.032,.417),ncol=6,frameon=False,fontsize=10,columnspacing=1.1,handletextpad=.25)
# conteos medidos dentro de cada blanco
def mide(g,a,t,v):return int((a[rasterize([g],out_shape=a.shape,transform=t)==1]==v).sum())
J={1:'Falla',2:'Falla',3:'Falla',4:'Falla',5:'Falla',6:'Pórfido',7:'Pórfido',8:'Pórfido'}
PR={1:2,2:2,3:3,4:4,5:3,6:2,7:4,8:4}  # versiones de la mascara (de 4) en que aparece
cx=(.055,.135,.245,.45,.62,.79,.885);y=.372
for x,t in zip(cx,('Blanco','Tamaño','ASTER','PRISMA','Sentinel-2 (arcillas)','Junto a','Pruebas')):T(x,y,t,11.2,weight='bold',va='center')
h=.0298
for n,i in enumerate((4,7,8,1,2,3,5,6)):
    g=bl[bl.id==i].geometry.iloc[0];yy=y-.031-n*h-(.007 if n>2 else 0);rb=i in ROB
    if rb:F.add_artist(Rectangle((.04,yy-h/2),.92,h,transform=F.transFigure,fc='#e7ecf1',ec='none',zorder=-1))
    fi,ar,s2,ca,di=mide(g,fil,TR,1),mide(g,arg,TR,1),mide(g,s2a,TR,1),mide(g,sc,TP,1),mide(g,sc,TP,4)
    assert (ca+di>0)==rb,i
    with rasterio.open(B+'prisma/prisma_desnudo.tif') as d_:nd=mide(g,d_.read(1),d_.transform,1)
    assert (nd>0)==rb,(i,nd)  # los blancos sin PRISMA no tenian ninguna celda analizable
    j=lambda *p:' + '.join(f'{v} {s}' for v,s in p if v) or 'sin dato'
    ha_=f'{g.area/1e4:.1f}'.replace('.',',')+' ha'
    for x,t in zip(cx,(f'B{i}',ha_,j((fi,'fílica'),(ar,'argílica')),j((ca,'caolinita'),(di,'dickita')),f'{s2}',J[i],f'{PR[i]} de 4')):
        T(x,yy,t,11.2,va='center',weight='bold' if x==cx[0] or(rb and x==cx[3]) else 'normal',color='#9aa3ab' if t=='sin dato' else INK)
    print(i,ha_,'fil',fi,'arg',ar,'s2',s2,'cao',ca,'dic',di)
T(.04,.0855,'Los números son celdas de 30 m. "Sin dato": PRISMA no tuvo ahí ninguna celda de roca expuesta sin nube ni sombra.\n"Pruebas": en cuántas de las 4 versiones del filtro de roca expuesta aparece el blanco.',10,color='#44505b',va='center',linespacing=1.4)
F.add_artist(Line2D([.04,.96],[.069,.069],color='#c9ced3',lw=1))
T(.04,.057,'Víctor Julián Rico Arévalo · Universidad Nacional de Colombia · 2026',11.5,weight='semibold',va='center')
T(.04,.027,'Fondo: roca por edad, colores de la carta ICS v2026/06 (CC BY 4.0). Geología: SGC 2015 (1:1.000.000). ASTER: NASA/METI. Contiene datos Copernicus Sentinel modificados (2024).\n'+CRED.replace(' Project','\nProject')+' Símbolos ampliados.',8.1,color='#555',va='center',linespacing=1.4)
F.savefig(OUT+'linkedin_8_blancos_4x5.png',dpi=200,facecolor='white')
