"""Mapa de alteracion con colores geologicos. Uso: python mapa_geologico.py, despues de los pasos 1 a 5.
Color = mineral o roca; forma = sensor. Fondo por edad con los RGB exactos de la carta ICS v2026/06."""
import sys,json,numpy as np,rasterio,geopandas as gpd
from shapely.geometry import Point
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt,matplotlib.patheffects as pe
from matplotlib.patches import Patch,Rectangle,FancyArrow
from matplotlib.lines import Line2D
from matplotlib.ticker import MultipleLocator,FuncFormatter
from matplotlib.colors import to_rgb
from rasterio.features import rasterize
from rasterio.transform import Affine
from rasterio.windows import from_bounds
from scipy import ndimage as ni
from comun import DATOS,SALIDAS,S2_PREF,SGC
P,B,OUT=DATOS+'/',SALIDAS+'/',SALIDAS+'/figuras/';C=32618
plt.rcParams.update({'font.family':['Inter','DejaVu Sans'],'hatch.linewidth':.5,'pdf.fonttype':42})
INK='#1d2731'
def rgb1(c):return tuple(v/255 for v in c)
# ---- roca: RGB exactos de la carta ICS v2026/06 (PDF), sin aclarar.
# Regla: si la edad de la unidad cabe en una division de la carta, se usa el color de esa division (la mas pequena que la contiene);
# si cruza un limite de sistema, el de la division donde cae la mayor parte de su duracion.
G=[('Q','Cuaternario',('Q-g','Q-ca'),'Depósitos glaciares y aluviales',(249,249,127),None),
   ('N','Mioceno',('n4n6-Hi',),'Pórfidos',(255,255,0),'+++'),
   ('E','Paleoceno',('E1-Sc',),'Conglomerados y arenitas',(253,167,95),None),
   ('K','Cretácico',('b6k6-Stm','b2k1-Sm'),'Lodolitas y calizas',(127,198,78),None),
   ('K1','Cretácico Inferior',('b4b6-Sm',),'Arenitas y calizas',(140,205,87),None),
   ('b1','Berriasiano',('b1-Sct',),'Cuarzoarenitas',(140,205,96),None),
   ('J','Jurásico',('J-Pi',),'Granitoides',(52,178,201),'+'),
   ('P','Pérmico',('C2P-Sm',),'Limolitas y calizas',(240,64,40),None),
   ('D','Devónico Inferior',('S4D1-Mbg',),'Metasedimentitas',(229,172,77),None),
   ('O','Ordovícico',('OS1-Mbg','OS1-Mmg'),'Esquistos y ortogneises',(0,146,112),None),
   ('T','Tónico',('MP3NP1-Mag2',),'Gneises y migmatitas',(254,191,78),None)]
PROP,FIL,ARG,DIC,S2C='#2e7d32','#ffd400','#e8590c','#8e0f6b','#ffffff'
# ---- datos
aoi=gpd.read_file(P+'Area_4326.shp').to_crs(C);A0=aoi.geometry.iloc[0]
def r1(p):
    with rasterio.open(B+p) as s:return s.read(1),s.transform
arg,TR=r1('aster/aster_argilica_variante.tif');fil,_=r1('aster/aster_filica_variante.tif');pro,_=r1('aster/aster_propilitica_variante.tif')
s2a,_=r1('datos/s2_B11B12_anomalia_30m.tif');sc,TP=r1('prisma/prisma_SAM_clases.tif')
ma=rasterize([A0],out_shape=arg.shape,transform=TR)==1
d=SGC+'/'
u=gpd.read_file(d+'sgc_mgc2015_ucs.geojson').to_crs(C).clip(aoi);f=gpd.read_file(d+'sgc_mgc2015_fallas.geojson').to_crs(C)
lb=gpd.read_file(B+'geologia/falla_LaBaja_Angostura_MGC2015.gpkg').to_crs(C);f=f.drop(index=15).clip(aoi)
bl=gpd.read_file(B+'blancos/blancos.gpkg').dissolve('id').reset_index()
CAP=[('pro',pro==1,TR,PROP,'s','Propilítica: clorita, epidota (ASTER)'),
     ('s2',(s2a==1)&ma,TR,S2C,'D','Arcillas sin diferenciar (Sentinel-2)'),
     ('fil',fil==1,TR,FIL,'s','Fílica: sericita, illita (ASTER)'),
     ('arg',arg==1,TR,ARG,'s','Argílica: caolinita, alunita (ASTER)'),
     ('cao',sc==1,TP,ARG,'o','Caolinita (PRISMA)'),('dic',sc==4,TP,DIC,'o','Dickita (PRISMA)')]
N={k:int(m.sum()) for k,m,*_ in CAP};print(N);assert N=={'pro':458,'s2':541,'fil':274,'arg':358,'cao':213,'dic':3}
cen=lambda m,t:t*(np.nonzero(m)[1]+.5,np.nonzero(m)[0]+.5)
CAL,VET=(726700,812690),(735010,808530)
ROB=(4,7,8);sh=lambda w=3:[pe.withStroke(linewidth=w,foreground='white')]
def geologia(ax,esc=1):
    vistos=set()
    for _,n,ss,d_,c,h in G:
        g=u[u.SIMBOLOUC.isin(ss)];vistos|=set(ss);assert len(g),ss
        g.plot(ax=ax,fc=rgb1(c),ec='white',lw=.6*esc,zorder=1)
        if h:g.plot(ax=ax,fc='none',ec=INK,hatch=h,lw=0,alpha=.35,zorder=1.1)
    falta=u[~u.SIMBOLOUC.isin(vistos)];assert falta.area.sum()<1e4,falta[['SIMBOLOUC']]
    f.plot(ax=ax,color='black',lw=.9*esc,zorder=2)
    b=lb.buffer(1000).intersection(A0);b.boundary.plot(ax=ax,color=INK,lw=.9*esc,ls=(0,(5,3)),zorder=2.5)
    lb.clip(aoi).plot(ax=ax,color='black',lw=2.6*esc,zorder=3)
    aoi.boundary.plot(ax=ax,color=INK,lw=1.3*esc,zorder=6)
def puntos(ax,s,lw):
    for k,m,t,c,mk,l in CAP:
        x,y=cen(m,t);ax.scatter(x,y,s=s*(.75 if mk=='D' else 1.15 if mk=='o' else 1)*2.1,marker=mk,fc='white',ec='none',zorder=4.4 if k=='s2' else 4.8);ax.scatter(x,y,s=s*(.75 if mk=='D' else 1.15 if mk=='o' else 1),marker=mk,fc=c,ec='#5b4636' if k=='s2' else INK,lw=lw*(1.6 if k=='s2' else 1),zorder=4.5 if k=='s2' else 5)
def lugares(ax,fs):
    for n,(x,y),o,ha in(('California',CAL,(0,fs*.8),'center'),('Vetas',VET,(-fs*.7,-fs*.9),'right')):
        ax.plot(x,y,'o',ms=fs*.6,mfc='white',mec='black',mew=fs*.12,zorder=8)
        ax.annotate(n,(x,y),xytext=o,textcoords='offset points',fontsize=fs,weight='semibold',style='italic',ha=ha,va='center' if o[0] else 'bottom',zorder=9,path_effects=sh())
def escala(ax,x,y,fs,h=230,pasos=((0,2),(2,4),(4,6))):
    for i,(a,b) in enumerate(pasos):ax.add_patch(Rectangle((x+a*1000,y),(b-a)*1000,h,fc='black' if i%2==0 else 'white',ec='black',lw=.8,zorder=10))
    for v in sorted({q for p in pasos for q in p}):ax.text(x+v*1000,y+h*1.6,f'{v}'+(' km' if v==pasos[-1][1] else ''),ha='center',va='bottom',fontsize=fs,zorder=10,path_effects=sh())
def norte(ax,x,y,fs):
    ax.add_patch(FancyArrow(x,y,0,1700,width=170,head_width=720,head_length=800,length_includes_head=True,fc='black',ec='white',lw=.6,zorder=10));ax.text(x,y+1800,'N',ha='center',va='bottom',fontsize=fs,weight='bold',zorder=10,path_effects=sh())
def etiqueta(ax,i,xy,off,fs):
    ax.annotate(f'B{i}',xy,xytext=off,textcoords='offset points',fontsize=fs,weight='bold' if i in ROB else 'medium',ha='center',va='center',zorder=12,color='white' if i in ROB else INK,
        bbox=dict(boxstyle='round,pad=.25',fc=INK if i in ROB else 'white',ec=INK,lw=.8),arrowprops=dict(arrowstyle='-',lw=.9,color=INK))
CRED='PRISMA Product - © Italian Space Agency (ASI) (2019). All rights reserved. Project carried out using ORIGINAL PRISMA Products - © Italian Space Agency (ASI).'
x0,y0,x1,y1=aoi.total_bounds
hg=[Patch(fc=rgb1(c),ec='#555',lw=.5,hatch=h and h[:1]*2,label=f'{n}: {d_[0].lower()+d_[1:]} ({", ".join(ss)})') for _,n,ss,d_,c,h in G]
def ha(ms):return [Line2D([],[],ls='',marker=mk,mfc=c,mec='#5b4636' if k=='s2' else INK,mew=1.1 if k=='s2' else .6,ms=ms*(.85 if mk=='D' else 1),label=f'{l}: {N[k]}') for k,m,t,c,mk,l in [CAP[i] for i in(0,2,3,4,5,1)]]
def completo():
    fig=plt.figure(figsize=(13,13.7));ax=fig.add_axes([.055,.327,.925,.612]);geologia(ax);puntos(ax,11,.25);lugares(ax,12)
    # etiquetas movidas a mano para que no se tapen: simbolo, posicion automatica, posicion nueva
    MOV=[('MP3NP1-Mag2',735500,810150,729600,818600),('n4n6-Hi',735750,809350,734750,809550),('b4b6-Sm',749300,809650,749500,812700),('b6k6-Stm',750400,809650,751100,811300),('OS1-Mmg',752700,814650,752500,813000),('OS1-Mmg',744600,806650,744700,803500),('OS1-Mbg',740200,809700,741900,812050),('OS1-Mmg',740400,814100,740650,813100)]
    for _,q in u.explode(index_parts=False).iterrows():
        if q.geometry.area<2.5e6 and q.SIMBOLOUC!='n4n6-Hi':continue
        if q.geometry.area<5e5:continue
        c=q.geometry.representative_point();X,Y=min(MOV,key=lambda m:(m[0]!=q.SIMBOLOUC,np.hypot(m[1]-c.x,m[2]-c.y)))[3:] if any(m[0]==q.SIMBOLOUC and np.hypot(m[1]-c.x,m[2]-c.y)<900 for m in MOV) else (c.x,c.y);assert q.geometry.contains(Point(X,Y)) or X==734750,(q.SIMBOLOUC,X,Y);ax.text(X,Y,q.SIMBOLOUC,fontsize=7.8,ha='center',va='center',color=INK,weight='semibold',zorder=4.2,path_effects=sh(2.2))
    bl.buffer(60).boundary.plot(ax=ax,color='black',lw=1.5,zorder=7)
    O={1:(28,14),2:(-34,24),3:(36,16),4:(-52,2),5:(30,-30),6:(-44,14),7:(44,20),8:(44,-16)}
    for _,q in bl.iterrows():etiqueta(ax,q.id,(q.geometry.centroid.x,q.geometry.centroid.y),O[q.id],11)
    ax.set_xlim(x0-300,x1+300);ax.set_ylim(y0-300,y1+300);ax.set_aspect('equal')
    fm=FuncFormatter(lambda v,_:f'{int(v):,}'.replace(',',' '))
    for a in(ax.xaxis,ax.yaxis):a.set_major_locator(MultipleLocator(5000));a.set_major_formatter(fm)
    ax.tick_params(labelsize=9);plt.setp(ax.get_yticklabels(),rotation=90,va='center');ax.set_xlabel('Este (m), WGS 84 / UTM zona 18N',fontsize=9.5);ax.set_ylabel('Norte (m)',fontsize=9.5)
    escala(ax,x1-7600,y0+700,10);norte(ax,x1-1500,y1-3600,14)
    fig.text(.055,.966,'Alteración hidrotermal y blancos en California-Vetas (Santander, Colombia)',fontsize=17,weight='bold',color=INK)
    he=[Line2D([],[],color='black',lw=2.6,label='Falla La Baja-Angostura'),Line2D([],[],color=INK,lw=.9,ls=(0,(5,3)),label='Franja de 1 km a la falla'),Line2D([],[],color='black',lw=.9,label='Otras fallas'),
        Patch(fc=INK,label='Blanco con 3 sensores (B4, B7, B8)'),Patch(fc='white',ec=INK,label='Blanco con 2 sensores'),Line2D([],[],ls='',marker='o',mfc='white',mec='black',mew=1.4,ms=8,label='Casco urbano')]
    for t,h,x in(('Alteración: color = mineral, forma = sensor (celdas)',ha(8),.05),('Roca: color por edad, carta ICS 2026/06',hg,.365),('Estructuras y blancos',he,.765)):
        l=fig.legend(handles=h,title=t,loc='upper left',bbox_to_anchor=(x,.292),fontsize=9.1,title_fontsize=10,frameon=False,labelspacing=.42);l._legend_box.align='left';l.get_title().set_weight('bold')
    fig.text(.055,.012,'Las unidades que cruzan dos sistemas llevan el color de la división donde cae la mayor parte de su duración: C2P-Sm (Pensilvánico-Pérmico), S4D1-Mbg (Prídoli-Devónico Inferior),\nOS1-Mbg y OS1-Mmg (Ordovícico-Llandovery) y MP3NP1-Mag2 (Esténico-Tónico). Colores: carta cronoestratigráfica v2026/06, © International Commission on Stratigraphy (CC BY 4.0).\n'
        'Símbolos ampliados: cada celda mide 30 × 30 m. Geología: Mapa Geológico de Colombia 2015, SGC (1:1.000.000). ASTER 2000 (NASA/METI). Contiene datos Copernicus Sentinel modificados (2024).\n'
        +CRED+'\nElaboración: Víctor Julián Rico Arévalo.',fontsize=7.9,color='#444',va='bottom',linespacing=1.5)
    fig.savefig(OUT+'mapa_alteracion_colores_geologicos.png',dpi=300,facecolor='white');fig.savefig(OUT+'mapa_alteracion_colores_geologicos.pdf',facecolor='white');plt.close(fig)
def rgb(e):
    o=[]
    for b in('B04','B03','B02'):
        with rasterio.open(S2_PREF+f'{b}_20m.jp2') as s:
            w=from_bounds(*e,Affine(20,0,699960,0,-20,900000));o.append(np.clip((s.read(1,window=w,out_shape=(int((e[3]-e[1])/20),int((e[2]-e[0])/20))).astype('f4')-1000)/1e4/.24,0,1)**.75)
    return np.dstack(o)
def linkedin():
    F=plt.figure(figsize=(10.8,13.5),facecolor='white');T=lambda x,y,s,z,**k:F.text(x,y,s,fontsize=z,color=k.pop('color',INK),**k)
    T(.04,.957,'¿Dónde aflora la alteración hidrotermal?',29,weight='bold');T(.04,.932,'Distrito minero de California-Vetas, Santander (Colombia). ASTER + PRISMA + Sentinel-2',14.6,color='#44505b')
    ax=F.add_axes([.04,.395,.92,.525]);geologia(ax);puntos(ax,13,.25);lugares(ax,16);ax.set_axis_off()
    ax.set_xlim(x0-50,x1+50);ax.set_ylim(y0-50,y1+50);ax.set_aspect('equal')
    for i,o in((4,(-66,26)),(7,(66,24)),(8,(70,-14))):
        q=bl[bl.id==i].geometry.iloc[0].centroid;etiqueta(ax,i,(q.x,q.y),o,17)
    ax.annotate('Falla La Baja-Angostura',(728900,814380),xytext=(28,-26),textcoords='offset points',fontsize=13.5,weight='semibold',rotation=36,ha='center',va='center',zorder=9,path_effects=sh())
    escala(ax,x1-7400,y0+600,13);norte(ax,x1-1400,y1-3500,18)
    # detalles sobre imagen real
    for (i,e,t),px in zip(((4,(731400,815530,733200,817330),'B4: fílica junto a la falla'),(7,(735500,807900,737300,809700),'B7 y B8: argílica junto al pórfido')),(.04,.275)):
        a=F.add_axes([px,.165,.222,.1776]);a.imshow(rgb(e),extent=(e[0],e[2],e[1],e[3]),interpolation='bilinear')
        for k,m,tt,c,mk,l in CAP:
            if k in('pro',):continue
            x,y=cen(m,tt)
            for X,Y in zip(x,y):
                if e[0]<X<e[2] and e[1]<Y<e[3]:a.add_patch(Rectangle((X-15,Y-15),30,30,fc=c if k!='s2' else 'none',ec='white' if k=='s2' else INK,lw=.9 if k=='s2' else .4,zorder=4 if k=='s2' else 5))
        a.add_patch(Rectangle((e[0]+90,e[1]+90),500,28,fc='white',ec='black',lw=.5,zorder=9));a.text(e[0]+340,e[1]+140,'500 m',color='white',fontsize=11,ha='center',va='bottom',weight='semibold',path_effects=[pe.withStroke(linewidth=2,foreground='black')],zorder=9)
        a.set(xlim=(e[0],e[2]),ylim=(e[1],e[3]),xticks=[],yticks=[]);T(px,.352,t,10.6,weight='bold')
    def ley(h,t,x,y,fs):
        l=F.legend(handles=h,title=t,loc='upper left',bbox_to_anchor=(x,y),fontsize=fs,title_fontsize=fs+.8,frameon=False,labelspacing=.42,borderaxespad=0,handlelength=1.5,handletextpad=.6);l._legend_box.align='left';l.get_title().set_weight('bold')
    H=[Line2D([],[],ls='',marker='s',mfc=c,mec=INK,ms=11,label=t) for c,t in((PROP,'Propilítica: clorita, epidota'),(FIL,'Fílica: sericita, illita'),(ARG,'Argílica: caolinita, alunita'),(DIC,'Dickita'))]+[Line2D([],[],ls='',marker='D',mfc='white',mec='#5b4636',mew=1.4,ms=9,label='Arcillas sin diferenciar')]
    ley(H,'Alteración (color = mineral)',.515,.366,12.6)
    CORTO=dict(Q='Depósitos',E='Conglomerados',O='Esquistos y gneises')
    H2=[Patch(fc=rgb1(c),ec='#555',lw=.5,hatch=h and h[:1]*2,label=f'{CORTO.get(k,d_)} ({n.replace("Inferior","Inf.")})') for k,n,ss,d_,c,h in G]
    ley(H2[:6],'Roca (color por edad, carta ICS 2026/06)',.515,.224,10);ley(H2[6:],' ',.747,.224,10)
    T(.82,.352,'Forma = sensor',12,weight='bold');T(.82,.318,'■  ASTER\n●  PRISMA\n◆  Sentinel-2',12,va='center',linespacing=1.5,family='DejaVu Sans')
    T(.04,.146,'Recuadros: celdas de 30 m sobre Sentinel-2.',10.5,color='#44505b')
    F.add_artist(Line2D([.04,.96],[.083,.083],color='#c9ced3',lw=1))
    T(.04,.069,'Víctor Julián Rico Arévalo · Universidad Nacional de Colombia · 2026',12.5,weight='semibold',va='center')
    T(.04,.032,'Geología: Mapa Geológico de Colombia 2015, SGC (1:1.000.000). ASTER: NASA/METI. Contiene datos Copernicus Sentinel modificados (2024). Colores: carta ICS v2026/06 (CC BY 4.0).\n'+CRED.replace(' Project','\nProject')+' Símbolos ampliados.',8.1,color='#555',va='center',linespacing=1.45)
    F.savefig(OUT+'linkedin_mapa_4x5.png',dpi=200,facecolor='white');plt.close(F)
completo();linkedin()
