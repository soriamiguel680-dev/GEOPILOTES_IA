"""Simulador DIDACTICO de platea rígida con interacción simplificada de 2 x N pilotes.

Datos base: Informe Final Cimentaciones Pilotes Excavados.VF (Grupo 2, secciones 6 y 7).
NO es análisis FEM ni respuesta dinámica, NO apto para construcción.
"""
from dataclasses import dataclass
import numpy as np

ANCHO=6.0
LARGO=16.7
ESPESOR_PLATEA=0.6
PISOS=7
GAMMA_CONCRETO=2.4
D0=0.5
L_PILOTE=16.0
FS=3.0
P_EDIFICIO0=ANCHO*LARGO*PISOS*1.0
P_PLATEA=ANCHO*LARGO*ESPESOR_PLATEA*GAMMA_CONCRETO
P_BASE=P_EDIFICIO0+P_PLATEA
# Capacidades por pilote, tn-f, tablas 20 y 21 del informe
BASE_CAPACIDADES={
    'Meyerhof':dict(punta=400.55,fuste=163.52,fuste_red=74.14),
    'Aoki y Velloso':dict(punta=267.04,fuste=201.82,fuste_red=96.39),
    'Décourt y Quaresma':dict(punta=388.77,fuste=297.67,fuste_red=134.56),
}
SPT_Z=np.arange(1.3,16.4,1.0)
SPT_N=np.array([12,14,16,21,30,28,37,35,47,42,39,45,47,44,49,53],dtype=float)
SPT_FSL=np.array([np.nan, .852,.739,.609,.859,.659,1.511,1.485,1.474,1.055,.796,1.049,1.099,1.635,1.681,1.734])
SPT_SUCS=['SM','SM','SM','SP','SP','SP','SM','SM','SP','SP','SP','SP','SP','SM','SM','SM']
ESTRATOS=[(0.,2.,'SM',1.70),(2.,3.5,'SM',1.90),(3.5,7.,'SP',2.02),(7.,9.,'SM',1.96),(9.,14.,'SP',2.04),(14.,19.,'SM',2.05)]
PERDIDA_FRICCION=[(2.,7.),(10.,14.)]  # intervalos conservadores del cap. 6.8


def ubicaciones(n_por_fila=5):
    """2 filas, n_por_fila entre 4 y 6. Los ejes extremos mantienen bordes 1.35 m."""
    n=int(n_por_fila)
    if n not in (4,5,6):raise ValueError('Se permiten las distribuciones 2x4, 2x5 o 2x6')
    xs=[1.,ANCHO-1.]
    ys=np.linspace(1.35,LARGO-1.35,n)
    coords=np.array([(x,y) for y in ys for x in xs],dtype=float)
    ids=[f'P{j+1:02d}' for j in range(len(coords))]
    return coords,ids


def eficiencia_cl(diametro=0.5,n_por_fila=5):
    m,n=2,int(n_por_fila)
    sx,sy=4.,14./(n-1)
    theta=np.degrees(np.arctan(diametro/min(sx,sy)))
    eta=1-theta*((m-1)*n+(n-1)*m)/(90*m*n)
    return float(eta)


def capacidades(diametro=0.5,perdida_friccion=True):
    ratio=diametro/D0
    out={}
    for metodo,d in BASE_CAPACIDADES.items():
        qp=d['punta']*ratio**2
        qf=(d['fuste_red'] if perdida_friccion else d['fuste'])*ratio
        out[metodo]={'Qpunta':qp,'Qfuste':qf,'Qultima':qp+qf,'Qadm':(qp+qf)/FS}
    return out


def carga_servicio(carga_piso=1.0,extra_tnf=0.):
    return float(ANCHO*LARGO*PISOS*carga_piso+P_PLATEA+extra_tnf)


def _c_basica(coords,diametro=0.5,cp=0.135,ablandamiento=0.,beta=0.30):
    # Calibración al escenario del informe (tabla 25, Cp=0.135):
    # asentamiento individual 14.94 mm, grupo ~44.81 mm, Pp=84.5688 tnf.
    # No constituye una rigidez medida. Los efectos de D y suelo son hipótesis exploratorias.
    radio=D0/diametro
    rho_ind_base=(2.34*radio**2 + (12.34+.26)*(cp/.135)*radio)
    c0=rho_ind_base/(P_BASE/10.)  # mm/tnf
    dist=np.linalg.norm(coords[:,None,:]-coords[None,:,:],axis=2)
    infl=np.exp(-(dist/6.0)**2)
    np.fill_diagonal(infl,0.)
    # Término de asentamiento profundo común (rank-1): reproduce rho_grupo=44.81 mm
    # en el caso base sin exagerar la concentración en los pilotes de esquina.
    alpha_comun=0.11105
    C=c0*(np.eye(len(coords))+beta*infl+alpha_comun*np.ones((len(coords),len(coords))))*(1+ablandamiento)
    return C


def _resolver_rigido(coords,c,P,e_x,e_y):
    """Contactos compresivos Q>=0; asentamiento plano w_i=u0+ax(x-xc)+ay(y-yc).

    Resuelve la compatibilidad en apoyos activos y las tres ecuaciones de equilibrio.
    El método no modela momentos internos, flexión ni punzonamiento de la platea.
    """
    xy0=np.array([ANCHO/2,LARGO/2])
    xy=coords-xy0
    A=np.column_stack((np.ones(len(coords)),xy[:,0],xy[:,1]))
    b=np.array([P,P*e_x,P*e_y],dtype=float)
    activo=np.ones(len(coords),dtype=bool)
    q=np.zeros(len(coords))
    u=np.zeros(3)
    for _ in range(len(coords)):
        ia=np.where(activo)[0]
        if len(ia)<3:raise ValueError('No quedan 3 apoyos para sostener la platea: excentricidad excesiva')
        Ca=c[np.ix_(ia,ia)]
        Aa=A[ia,:]
        ca_a=np.linalg.solve(Ca,Aa)
        mat=Aa.T@ca_a
        u=np.linalg.solve(mat,b)
        qa=ca_a@u
        if np.min(qa)>=-1e-8:
            q[:]=0
            q[ia]=np.maximum(qa,0)
            return q,u,A
        # Un pilote no toma tracción: eliminar apoyo con fuerza más negativa.
        activo[ia[np.argmin(qa)]]=False
    raise ValueError('No pudo resolverse el contacto de la platea')


def calcular(n_por_fila=5,diametro=.5,carga_piso=1.,extra_tnf=0.,ex=0.,ey=0.,cp=.135,
            perdida_friccion=True,ablandamiento=0.):
    coords,ids=ubicaciones(n_por_fila)
    if not(.35<=diametro<=.8 and .075<=cp<=.2):raise ValueError('Parámetros fuera de rango')
    if not(0<=ablandamiento<=1.5):raise ValueError('Ablandamiento fuera de rango')
    P=carga_servicio(carga_piso,extra_tnf)
    if P<=0:raise ValueError('La carga debe ser positiva')
    C=_c_basica(coords,diametro,cp,ablandamiento)
    q,u,A=_resolver_rigido(coords,C,P,ex,ey)
    # Asentamientos al nivel de la cabeza de los pilotes, mm. La platea se supone rigida.
    w=A@u
    e=eficiencia_cl(diametro,n_por_fila)
    caps=capacidades(diametro,perdida_friccion)
    qadm_adoptada=caps['Aoki y Velloso']['Qadm']
    qadm_ef_pila=qadm_adoptada*e
    n=len(q)
    comp_ady=[]
    # Distorsión angular considerando diferencias de asentamiento entre cabezas vecinas.
    for i in range(n):
        for j in range(i+1,n):
            dist=np.linalg.norm(coords[i]-coords[j])
            if abs(coords[i,0]-coords[j,0])<1e-6 and abs(coords[i,1]-coords[j,1])<5.0 or (abs(coords[i,1]-coords[j,1])<1e-6 and abs(coords[i,0]-coords[j,0])<5.0):
                comp_ady.append((ids[i],ids[j],abs(w[i]-w[j]),dist,abs(w[i]-w[j])/(dist*1000)))
    peor=max(comp_ady,key=lambda a:a[4]) if comp_ady else (None,None,0,1,0)
    return {'coords':coords,'ids':ids,'q':q,'w':w,'u':u,'P':P,'P_platea':P_PLATEA,
            'eta':e,'caps':caps,'Qadm_pila_ef':qadm_ef_pila,'Qadm_grupo':n*qadm_ef_pila,
            'razon_grupo':n*qadm_ef_pila/P,'utilizaciones':q/qadm_ef_pila,
            'max_util':max(q/qadm_ef_pila),'w_media':float(np.mean(w)),
            'w_min':float(np.min(w)),'w_max':float(np.max(w)),'w_diff':float(np.max(w)-np.min(w)),
            'peor_par':peor,'distorsion_max':peor[4], 'grupo_n':n,
            'C':C,'entrada':{'n_por_fila':n_por_fila,'diametro':diametro,'carga_piso':carga_piso,
            'extra_tnf':extra_tnf,'ex':ex,'ey':ey,'cp':cp,
            'perdida_friccion':perdida_friccion,'ablandamiento':ablandamiento}}


def recalcular_sensibilidad(datos, valores, campo):
    parametros=dict(datos['entrada'])
    datos_y=[]
    for v in valores:
        parametros[campo]=float(v)
        o=calcular(**parametros)
        datos_y.append([o['w_max'],o['max_util'],o['Qadm_grupo'],o['w_diff']])
    return np.array(datos_y)

if __name__=='__main__':
    a=calcular();print('P:',a['P'],'eta:',a['eta'],'Qadm grupo reducido:',a['Qadm_grupo']);print('Q por pilote',np.round(a['q'],3));print('asent',np.round(a['w'],2),'maxutil',a['max_util']);print('carga puntual',a['caps']['Aoki y Velloso']);print('distorsion',a['distorsion_max'])
