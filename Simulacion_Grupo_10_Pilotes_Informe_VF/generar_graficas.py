"""Ilustración estática de vista previa; la aplicación real es interactiva en Streamlit."""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import cm
from pathlib import Path
from modelo_grupo import calcular, ANCHO, LARGO,L_PILOTE, ESTRATOS
root=Path(__file__).resolve().parent
out=calcular();pts=out['coords'];q=out['q'];u=out['u'];w=out['w']
fig=plt.figure(figsize=(14.2,6.1),dpi=180)
ax=fig.add_subplot(121)
ax.fill([0,6,6,0],[0,0,16.7,16.7],color='#e2eef6',alpha=.65)
ax.plot([0,6,6,0,0],[0,0,16.7,16.7,0],color='#64748b',lw=2)
sc=ax.scatter(pts[:,0],pts[:,1],c=q,s=210,cmap='viridis',edgecolors='white',linewidths=1.7,zorder=5)
for (x,y),code,force in zip(pts,out['ids'],q):
 ax.annotate(f'{code}\n{force:.1f}',(x,y),xytext=(0,17),textcoords='offset points',fontsize=7.5,ha='center',va='bottom',zorder=7)
ax.set_xlim(-.5,6.9);ax.set_ylim(-.7,17.5);ax.set_aspect('equal');ax.set_xlabel('Frente (m)');ax.set_ylabel('Fondo (m)')
ax.set_title('Planta: reparto de carga de 10 pilotes',fontweight='bold',fontsize=12)
fig.colorbar(sc,ax=ax,fraction=.042,pad=.01,label='Carga por pilote (tnf)')
ax3=fig.add_subplot(122,projection='3d')
xx,yy=np.meshgrid(np.linspace(0,6,9),np.linspace(0,16.7,15));zz=-(u[0]+u[1]*(xx-3)+u[2]*(yy-8.35))*45/1000
ax3.plot_surface(xx,yy,zz,color='#8ab6cb',alpha=.78,edgecolor='#d1e7f4',linewidth=.35)
for i,(x,y) in enumerate(pts):
 ax3.plot([x,x],[y,y],[-w[i]*45/1000,-16],color='#475569',lw=3,alpha=.9)
 ax3.scatter([x],[y],[-w[i]*45/1000],c='#fc971e',s=30)
for z,lc in [(-2,'#0ea5e9'),(-7,'#ed6a6a'),(-14,'#ed6a6a')]:
 ax3.plot([0,6,6,0,0],[0,0,16.7,16.7,0],[z]*5,ls='--',lw=.9,color=lc,alpha=.75)
ax3.set(xlabel='Frente x (m)',ylabel='Fondo y (m)',zlabel='Profundidad (m)',zlim=(-18,1))
ax3.view_init(elev=18,azim=-62);ax3.set_box_aspect((.65,1.4,1.4))
ax3.set_title('Modelo 3D: platea rígida + 10 pilotes',fontweight='bold',fontsize=12)
fig.suptitle('GeoPilotes IA · Grupo 2 · Caso base: 845.69 tnf, Ø0.50 m, L=16 m, 2×5',fontsize=15,fontweight='bold')
fig.tight_layout(rect=(0,0,1,.94));fig.savefig(root/'graficas'/'vista_previa.png',bbox_inches='tight');plt.close(fig)
print(root/'graficas'/'vista_previa.png')
