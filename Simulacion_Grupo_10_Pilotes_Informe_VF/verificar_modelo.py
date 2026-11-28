"""Pruebas numéricas para el escenario base del informe y equilibrio de cargas."""
import numpy as np
from modelo_grupo import calcular,eficiencia_cl,carga_servicio,capacidades,ubicaciones,P_PLATEA

def cerca(a,b,tol,txt):
    assert abs(a-b)<=tol,(txt,a,b)

o=calcular()
cerca(o['P'],845.69,.03,'Pserv')
cerca(P_PLATEA,144.29,.03,'Peso platea')
cerca(o['eta'],.883,.001,'eta')
cerca(o['Qadm_grupo'],1069.2,.2,'Qadm grupo reducido')
cerca(o['caps']['Aoki y Velloso']['Qultima'],363.43,.01,'Qu Aoki reducido')
cerca(o['w_media'],44.81,.1,'asentamiento caso base')
assert o['grupo_n']==10
assert np.max(np.abs(o['q']-o['q'][::-1]))<1e-4
cerca(o['q'].sum(),o['P'],.001,'Sum Q=P')
assert np.max(np.abs(o['w']-o['w'][0]))<1e-5
assert np.all(o['q']>=0)

os=calcular(perdida_friccion=False)
cerca(os['Qadm_grupo'],1379.3,.3,'Qadm grupo estatico')

oc=calcular(ex=.45,ey=1.2)
coords=oc['coords'];c=coords-np.array([3,8.35])
cerca(oc['q'].sum(),oc['P'],.001,'Equilibrio P excéntrico')
cerca((oc['q']*c[:,0]).sum(),oc['P']*.45,.001,'Equilibrio Mx')
cerca((oc['q']*c[:,1]).sum(),oc['P']*1.2,.001,'Equilibrio My')
assert oc['w_diff']>0
assert len(ubicaciones(6)[0])==12
for n in [4,5,6]:
    v=calcular(n_por_fila=n,ex=.2,ey=.3)
    assert np.all(v['q']>=0)
print('OK: base 10 pilotes, capacidad estática, capacidad reducida, asentamientos, simetría, equilibrio excéntrico, 2x4/5/6.')
print('Caso base:',{k:round(o[k],3) for k in ['P','eta','Qadm_grupo','w_media','w_max','max_util']})
print('Q_i =',np.round(o['q'],2))
