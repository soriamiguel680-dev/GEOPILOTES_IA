"""Entrena IA emuladora SOLO con escenarios sintéticos del modelo numérico didáctico.
Ejecutar: python entrenar_ia.py
No usar como validación del suelo real.
"""
from pathlib import Path
import csv,joblib,numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.multioutput import MultiOutputRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score,mean_absolute_error
from modelo_grupo import calcular
BASE=Path(__file__).resolve().parent
RNG=np.random.default_rng(20261128)
X=[];Y=[];raw=[]
for k in range(6500):
    n=int(RNG.choice([4,5,6]));d=float(RNG.choice([.4,.45,.5,.55,.6,.65]))
    cp=float(RNG.uniform(.09,.18));piso=float(RNG.uniform(.65,1.5))
    adicional=float(RNG.uniform(0,220));ex=float(RNG.uniform(-.65,.65));ey=float(RNG.uniform(-1.6,1.6))
    perdida=bool(RNG.integers(0,2));soft=float(RNG.uniform(0,.35))
    row=[n,d,piso,adicional,ex,ey,cp,float(perdida),soft]
    try:o=calcular(n,d,piso,adicional,ex,ey,cp,perdida,soft)
    except (ValueError,np.linalg.LinAlgError):continue
    x=[o['w_max'],o['max_util']]
    X.append(row);Y.append(x)
    raw.append(row+x)
# Muestreo dirigido en torno a la configuración oficial del Grupo 2.
# Este muestreo académico enfatiza las predicciones cerca del caso de interés;
# no se incorporan mediciones reales ni se alteran las etiquetas simuladas.
for k in range(1800):
    n=5;d=.50
    cp=float(RNG.uniform(.10,.17));piso=float(RNG.uniform(.80,1.20))
    adicional=float(RNG.uniform(0,65));ex=float(RNG.uniform(-.22,.22));ey=float(RNG.uniform(-.7,.7))
    perdida=bool(RNG.integers(0,2));soft=float(RNG.uniform(0,.12))
    row=[n,d,piso,adicional,ex,ey,cp,float(perdida),soft]
    try:o=calcular(n,d,piso,adicional,ex,ey,cp,perdida,soft)
    except (ValueError,np.linalg.LinAlgError):continue
    x=[o['w_max'],o['max_util']]
    X.append(row);Y.append(x);raw.append(row+x)

X=np.asarray(X);Y=np.asarray(Y)
xtr,xte,ytr,yte=train_test_split(X,Y,test_size=.20,random_state=40)
reg=MultiOutputRegressor(HistGradientBoostingRegressor(max_iter=350,learning_rate=0.06,max_leaf_nodes=30,l2_regularization=.01,random_state=9))
reg.fit(xtr,ytr)
yp=reg.predict(xte)
rows=[]
for i,(label,unit) in enumerate([('Asentamiento máximo','mm'),('Utilización más exigida','fracción')]):
    rows.append({'Salida':label,'Unidad':unit,'R² de prueba sintética':round(float(r2_score(yte[:,i],yp[:,i])),4),
                 'Error absoluto medio':round(float(mean_absolute_error(yte[:,i],yp[:,i])),4)})
pack={'modelo':reg,'metricas':rows,'n_total':len(X),'feature_names':['n_por_fila','diametro','carga_piso','extra_tnf','ex','ey','cp','perdida_friccion','ablandamiento']}
(BASE/'modelo_ia').mkdir(exist_ok=True)
joblib.dump(pack,BASE/'modelo_ia'/'modelo_entrenado.joblib',compress=3)
with (BASE/'datos_base'/'escenarios_sinteticos.csv').open('w',newline='',encoding='utf-8') as f:
    wr=csv.writer(f)
    wr.writerow(pack['feature_names']+['asent_max_mm','max_utilizacion'])
    wr.writerows(raw)
with (BASE/'datos_base'/'metricas_ia.csv').open('w',newline='',encoding='utf-8') as f:
    wr=csv.DictWriter(f,fieldnames=rows[0].keys());wr.writeheader();wr.writerows(rows)
print('Muestras:',len(X),'\nMétricas:',rows)
