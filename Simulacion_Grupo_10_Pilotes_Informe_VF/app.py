"""GeoPilotes – platea 6 x 16.7m + 10 pilotes excavados (estudio académico UPC).
Lanzar: python -m streamlit run app.py
"""
import io
from pathlib import Path
import numpy as np
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from modelo_grupo import (ANCHO,LARGO,L_PILOTE,ESPESOR_PLATEA,P_PLATEA,
                          BASE_CAPACIDADES,SPT_Z,SPT_N,SPT_FSL,SPT_SUCS,
                          PERDIDA_FRICCION,ESTRATOS,calcular,recalcular_sensibilidad)

st.set_page_config(page_title='GeoPilotes | Grupo 2 · UPC',page_icon='🏗️',layout='wide', initial_sidebar_state='expanded')
st.markdown('''<style>
.block-container{padding-top:1.25rem;max-width:1450px}
h1,h2,h3{letter-spacing:-.015em}
[data-testid="stMetric"]{border:1px solid #52647b44;border-radius:12px;padding:.9rem 1rem;background:#71869b0a}
[data-testid="stSidebar"]{border-right:1px solid #64748b24}
div[data-testid="stAlert"]{border-radius:10px}
small{color:#728298}
</style>''',unsafe_allow_html=True)

st.title('GeoPilotes IA · Platea y grupo de pilotes excavados')
st.caption('Grupo 2 · Ingeniería de Cimentaciones, UPC · Caso Chimbote, Áncash · Informe final (capítulos 4–8)')
st.info('**Alcance:** simulación académica de una **platea rígida sobre pilotes axiales acoplados**. No es un modelo de elementos finitos ni un análisis dinámico del sismo. Las rigideces son supuestas/calibradas al informe; no usar para construcción.',icon='ℹ️')

with st.sidebar:
    st.header('Configuración del grupo')
    dis=st.selectbox('Retícula de pilotes',options=[5,4,6],format_func=lambda n:f'2 × {n} · {2*n} pilotes'+(' (informe)' if n==5 else ' · alternativa'))
    diam=st.slider('Diámetro del pilote (m)',min_value=.40,max_value=.65,value=.50,step=.05)
    st.caption('Longitud fija = 16.0 m; platea fija = 6.00 × 16.70 × 0.60 m')
    st.divider()
    st.header('Cargas y posición')
    carga_piso=st.slider('Carga por nivel (tnf/m²)',.60,1.50,1.00,.05)
    adicional=st.slider('Carga adicional de servicio (tnf)',0,300,0,10)
    ex=st.slider('Excentricidad transversal eₓ (m)',-.80,.80,0.,.05)
    ey=st.slider('Excentricidad longitudinal eᵧ (m)',-2.,2.,0.,.10)
    st.caption('Las excentricidades son escenarios supuestos: el informe no trae las reacciones de cada columna.')
    st.divider()
    st.header('Condición geotécnica')
    escenario=st.radio('Fricción lateral aportante',options=['Con pérdida por licuefacción','Estática íntegra'],index=0)
    perdida=escenario.startswith('Con pérdida')
    cp=st.slider('Coeficiente Cₚ de Vesic',.090,.180,.135,.005,help='Rango 0.09–0.18 del material de clase, pilotes perforados en arenas.')
    rebland=st.slider('Ablandamiento de rigidez (%)',0,60,0,5,help='Suposición exploratoria de reducción de rigidez. 0 % reproduce el escenario de asentamiento del informe.')/100
    st.divider()
    st.caption('El efecto sísmico se aproxima por pérdida de fricción en 2–7 y 10–14 m; no hay acelerograma, interacción lateral ni fricción negativa calculada.')

try:
    o=calcular(dis,diam,carga_piso,adicional,ex,ey,cp,perdida,rebland)
except Exception as e:
    st.error(f'No se pudo resolver este escenario: {e}. Reduce las excentricidades o cambia el número de pilotes.')
    st.stop()

ratio=o['Qadm_grupo']/o['P']
maxpil=o['max_util']
campos=[('Carga total',f"{o['P']:,.1f} tnf"),
        ('Capacidad grupo',f"{o['Qadm_grupo']:,.1f} tnf"),
        ('Mayor carga individual',f"{np.max(o['q']):.1f} tnf"),
        ('Asentamiento máximo',f"{o['w_max']:.1f} mm"),
        ('Relación de capacidad',f'{ratio:.2f} ×')]
metricas=st.columns(5)
for c,(lab,val) in zip(metricas,campos):c.metric(lab,val)
if ratio<1:
    st.error('La carga del escenario supera la capacidad admisible estimada del grupo. Esta condición NO se considera satisfecha.')
elif maxpil>1:
    st.warning('La capacidad total del grupo es suficiente, pero al menos un pilote supera su cuota equivalente η × Qadm individual en este modelo de rigidez. Revisar reparto de cargas y diseño.')
else:
    st.success('La capacidad estimada del grupo y la comparación exploratoria por pilote resultan suficientes para esta combinación de hipótesis. No equivale a una aprobación geotécnica.')
if o['distorsion_max']>1/500:
    st.warning(f'La distorsión angular máxima exploratoria supera 1/500: {o["distorsion_max"]:.5f}. Falta verificar la respuesta estructural real.')


def plan_grupo(out):
    xy=out['coords'];qs=out['q'];caps=out['Qadm_pila_ef']
    fig=go.Figure()
    fig.add_shape(type='rect',x0=0,y0=0,x1=ANCHO,y1=LARGO,line=dict(color='#95a5b5',width=3),fillcolor='rgba(90,125,155,.08)')
    fig.add_trace(go.Scatter(x=[3+out['entrada']['ex']],y=[8.35+out['entrada']['ey']],mode='markers',marker=dict(size=12,symbol='x',color='#d97706'),name='Resultante de carga'))
    fig.add_trace(go.Scatter(x=xy[:,0],y=xy[:,1],mode='markers+text',text=out['ids'],textposition='middle right',
        marker=dict(size=24,color=out['utilizaciones'],colorscale='RdYlGn_r',cmin=0,cmax=max(1.2,float(np.max(out['utilizaciones']))),
                    showscale=True,colorbar=dict(title='Q / (η·Qadm)',thickness=12)),
        customdata=np.column_stack((qs,out['w'],out['utilizaciones'])),
        hovertemplate='Pilote %{text}<br>Q=%{customdata[0]:.2f} tnf<br>ρ=%{customdata[1]:.2f} mm<br>Utilización=%{customdata[2]:.2f}<extra></extra>',name='Pilotes'))
    fig.update_layout(title=f'Planta de la platea · {out["grupo_n"]} pilotes · cargas individuales',height=590,
        margin=dict(l=10,r=10,b=10,t=55),xaxis=dict(title='Frente x (m)',range=[-.6,6.7],scaleanchor='y',scaleratio=1,dtick=1),
        yaxis=dict(title='Fondo y (m)',range=[-.7,17.4],dtick=2),legend=dict(orientation='h',y=-.09))
    return fig


def grafica_3d(out,exag=45):
    xy=out['coords'];q=out['q'];w=out['w'];u=out['u']
    xx=np.linspace(0,ANCHO,22);yy=np.linspace(0,LARGO,36);X,Y=np.meshgrid(xx,yy)
    W=u[0]+u[1]*(X-ANCHO/2)+u[2]*(Y-LARGO/2)
    Z=-exag*W/1000
    fig=go.Figure()
    fig.add_trace(go.Surface(x=X,y=Y,z=Z,surfacecolor=W,colorscale='Viridis',opacity=.88,
        colorbar=dict(title='Asent. (mm)',x=1.01,thickness=13),name='Platea',
        customdata=W,hovertemplate='x=%{x:.2f}m<br>y=%{y:.2f}m<br>Asent.=%{customdata:.2f}mm<extra>Platea</extra>'))
    # Trazas de pilotes; las cabezas siguen el plano deformado amplificado.
    for i,(x,y) in enumerate(xy):
        ztop=-exag*w[i]/1000
        fig.add_trace(go.Scatter3d(x=[x,x],y=[y,y],z=[ztop,-L_PILOTE],mode='lines',
            line=dict(color='#64748b',width=max(6,8*float(q[i])/max(float(max(q)),1.))),showlegend=False,
            hovertext=f'{out["ids"][i]} · Q {q[i]:.1f} tnf',hoverinfo='text'))
    fig.add_trace(go.Scatter3d(x=xy[:,0],y=xy[:,1],z=-exag*w/1000,
        mode='markers+text',text=out['ids'],textposition='top center',
        marker=dict(size=6,color=out['utilizaciones'],colorscale='RdYlGn_r',cmin=0,cmax=max(1.2,float(max(out['utilizaciones']))),
                    showscale=False,line=dict(color='white',width=1.2)),
        customdata=np.column_stack((q,w)),
        hovertemplate='%{text}<br>Carga: %{customdata[0]:.2f} tnf<br>Asentamiento: %{customdata[1]:.2f} mm<extra></extra>',showlegend=False))
    # Horizontes geotécnicos y napa con líneas de referencia, no sólidos estructurales.
    for zz,lab,col in [(-2,'NF: 2 m','#0891b2'),(-3.5,'3.5 m','#94a3b8'),(-7,'7 m','#ef4444'),(-9,'9 m','#64748b'),(-14,'14 m','#ef4444'),(-16,'Punta 16 m','#16a34a')]:
        fig.add_trace(go.Scatter3d(x=[0,ANCHO,ANCHO,0,0],y=[0,0,LARGO,LARGO,0],z=[zz]*5,
            mode='lines',line=dict(color=col,width=3,dash='dot'),name=lab,
            hoverinfo='name',showlegend=True))
    fig.update_layout(title=f'Vista 3D — placa y pilotes, desplazamiento vertical ×{exag} (exagerado)',
        scene=dict(xaxis=dict(title='Frente x (m)',range=[-.5,6.5]),
                   yaxis=dict(title='Fondo y (m)',range=[-.5,17.2]),
                   zaxis=dict(title='Profundidad (m)',range=[-18,1]),
                   aspectmode='manual',aspectratio=dict(x=.55,y=1.25,z=1.30),
                   camera=dict(eye=dict(x=1.65,y=-1.25,z=.85))),
        height=680,margin=dict(l=0,r=35,b=10,t=45),
        legend=dict(orientation='h',y=-.05,x=0),uirevision='same')
    return fig



def agregar_animacion_3d(fig, modelo_completo, exag, girar=False):
    """Frames Plotly 0-100% de carga: animación didáctica, sin análisis dinámico."""
    xy = modelo_completo['coords']
    u, w = modelo_completo['u'], modelo_completo['w']
    qs, utilizaciones = modelo_completo['q'], modelo_completo['utilizaciones']
    xx = np.linspace(0, ANCHO, 22)
    yy = np.linspace(0, LARGO, 36)
    X, Y = np.meshgrid(xx, yy)
    W = u[0] + u[1] * (X - ANCHO/2) + u[2] * (Y - LARGO/2)
    instantes = list(range(0, 101, 5))
    frames = []
    for porcentaje in instantes:
        factor = porcentaje / 100.0
        datos = [go.Surface(z=-exag*factor*W/1000, surfacecolor=factor*W, customdata=factor*W)]
        for i, (x, y) in enumerate(xy):
            datos.append(go.Scatter3d(
                z=[-exag*factor*w[i]/1000, -L_PILOTE],
                hovertext=f'{modelo_completo["ids"][i]} · carga aplicada {factor*qs[i]:.2f} tnf',
            ))
        datos.append(go.Scatter3d(
            z=-exag*factor*w/1000,
            marker=dict(color=factor*utilizaciones),
            customdata=np.column_stack((factor*qs, factor*w)),
        ))
        config = {}
        if girar:
            # La cámara rota; la estructura no se gira ni se desplaza lateralmente.
            angulo = np.arctan2(-1.25, 1.65) + factor * 2*np.pi
            config['scene'] = dict(camera=dict(eye=dict(
                x=float(2.05*np.cos(angulo)),
                y=float(2.05*np.sin(angulo)), z=0.9)))
        frames.append(go.Frame(name=str(porcentaje), data=datos,
                               traces=list(range(len(xy)+2)), layout=config))
    fig.frames = frames
    fig.update_layout(
        updatemenus=[dict(type='buttons', direction='left', x=0.01, y=1.10,
            showactive=False, buttons=[
                dict(label='▶ Reproducir', method='animate',
                     args=[None,dict(frame=dict(duration=230,redraw=True),
                                     transition=dict(duration=0),fromcurrent=False,mode='immediate')]),
                dict(label='⏸ Pausar', method='animate',
                     args=[[None],dict(mode='immediate',frame=dict(duration=0,redraw=False),
                                       transition=dict(duration=0))])])],
        sliders=[dict(active=0, x=.12, y=-.04, len=.76,
            currentvalue=dict(prefix='Carga aplicada: ', suffix=' %', visible=True),
            steps=[dict(label=str(porcentaje),method='animate',
                args=[[str(porcentaje)],dict(mode='immediate',
                     frame=dict(duration=0,redraw=True),transition=dict(duration=0))])
                     for porcentaje in instantes])],
        height=770, legend=dict(orientation='h',y=-.16,x=0),
    )
    return fig

def fsl_fig():
    fig=go.Figure()
    ok=np.isfinite(SPT_FSL)
    fig.add_trace(go.Scatter(x=SPT_FSL[ok],y=SPT_Z[ok],mode='lines+markers',name='FSL del informe',
                             marker=dict(size=8,color=np.where(SPT_FSL[ok]<1.25,'#dc2626','#16a34a'))))
    fig.add_vline(x=1.25,line_dash='dash',line_color='orange',annotation_text='Umbral académico 1.25')
    for z0,z1 in PERDIDA_FRICCION:
        fig.add_hrect(y0=z0,y1=z1,fillcolor='#ef4444',opacity=.075,line_width=0)
    fig.update_layout(height=470,xaxis_title='Factor de seguridad contra licuefacción (FSL)',
        yaxis_title='Profundidad (m)',yaxis=dict(autorange='reversed'),margin=dict(l=5,r=5,b=5,t=20))
    return fig


def columnas_datos(out):
    x=out['coords'][:,0];y=out['coords'][:,1]
    return pd.DataFrame({'Pilote':out['ids'],'X (m)':x,'Y (m)':y,'Carga Q (tnf)':out['q'],
        'Cuota η·Qadm (tnf)':np.full(len(x),out['Qadm_pila_ef']),
        'Utilización (%)':out['utilizaciones']*100,'Asentamiento (mm)':out['w']}).round(3)


tabs=st.tabs(['🏗️ Conjunto 3D','📍 Reparto de carga','🌊 Licuefacción y capacidad',
              '📈 Sensibilidad 2D/3D','🧠 Inteligencia artificial','📖 Metodología y límites'])

with tabs[0]:
    a,b=st.columns([3,1])
    with b:
        ampl=st.slider('Exageración de desplazamiento (solo dibujo)',10,80,45,5)
        animar=st.toggle('Animación automática (botón ▶)',value=True,
                         help='Reproduce la aplicación progresiva de carga. No es una simulación dinámica real.')
        girar=st.checkbox('Rotar la cámara durante la animación',value=False,disabled=not animar)
        etapa=100 if animar else st.slider('Carga aplicada en la visualización (%)',0,100,100,10,
            help='Progresión pedagógica de carga, no simula tiempo real')
        st.metric('Asentamiento medio',f"{o['w_media']:.2f} mm")
        st.metric('Diferencia máxima en la platea',f"{o['w_diff']:.2f} mm")
        st.metric('Distorsión entre pilotes vecinos',f"1/{(1/o['distorsion_max']):,.0f}" if o['distorsion_max']>0 else '0 (simétrica)')
        st.markdown('**Interpretación:** la superficie superior muestra el descenso y la inclinación de una **placa rígida**. Las columnas verticales son los diez pilotes, de 16 m; las líneas discontinuas señalan límites de estrato y nivel freático.')
    with a:
        o_vista=dict(o)
        porcentaje_inicial=0 if animar else etapa
        o_vista['q']=o['q']*porcentaje_inicial/100
        o_vista['w']=o['w']*porcentaje_inicial/100
        o_vista['u']=o['u']*porcentaje_inicial/100
        o_vista['utilizaciones']=o['utilizaciones']*porcentaje_inicial/100
        figura=grafica_3d(o_vista,ampl)
        if animar:
            figura=agregar_animacion_3d(figura,o,ampl,girar)
        st.plotly_chart(figura,use_container_width=True,config={'displaylogo':False})
    st.caption('Para **girar**: mantén clic izquierdo sobre el gráfico 3D y arrastra; **acercar**: usa la rueda del mouse. Para **animar la carga**, activa «Animación automática» y pulsa ▶ Reproducir sobre el gráfico. Es una animación pedagógica de la carga 0–100 %, NO un sismo real. Los asentamientos están visualmente exagerados.')

with tabs[1]:
    c1,c2=st.columns([1.2,1])
    with c1:st.plotly_chart(plan_grupo(o),use_container_width=True)
    with c2:
        st.subheader('Cada pilote recibe una carga distinta')
        fig=go.Figure(go.Bar(x=o['ids'],y=o['q'],marker_color=['#dc2626' if v>o['Qadm_pila_ef'] else '#0284c7' for v in o['q']]))
        fig.add_hline(y=o['Qadm_pila_ef'],line_dash='dash',line_color='#ef4444',annotation_text='Cuota equivalente η·Qadm')
        fig.update_layout(yaxis_title='Carga axial (tnf)',height=390,margin=dict(l=5,r=5,b=5,t=15))
        st.plotly_chart(fig,use_container_width=True)
        st.caption('El modelo contempla compatibilidad de asentamiento y carga excéntrica. La diferencia entre pilotes es un resultado del modelo supuesto, no una reacción real medida.')
    tabla=columnas_datos(o)
    st.dataframe(tabla,use_container_width=True,hide_index=True)
    st.download_button('Descargar resultados por pilote (CSV)',tabla.to_csv(index=False).encode('utf-8-sig'),
                       'cargas_asentamientos_placa_pilotada.csv',mime='text/csv',use_container_width=True)

with tabs[2]:
    a,b=st.columns(2)
    with a:
        st.subheader('Capacidad del pilote excavado')
        tcap=[]
        for met,r in o['caps'].items():
            tcap.append({'Método':met,'Punta (tnf)':r['Qpunta'],'Fuste (tnf)':r['Qfuste'],
                         'Última (tnf)':r['Qultima'],'Admisible (tnf)':r['Qadm']})
        st.dataframe(pd.DataFrame(tcap).round(2),hide_index=True,use_container_width=True)
        est=calcular(dis,diam,carga_piso,adicional,ex,ey,cp,False,rebland)
        red=calcular(dis,diam,carga_piso,adicional,ex,ey,cp,True,rebland)
        comp=pd.DataFrame({'Condición':['Estática íntegra','Sin fricción en tramos licuables'],
                           'Qadm conjunto (tnf)':[est['Qadm_grupo'],red['Qadm_grupo']],
                           'Carga (tnf)':[o['P']]*2,
                           'Qadm / carga':[est['razon_grupo'],red['razon_grupo']]})
        st.dataframe(comp.round(2),hide_index=True,use_container_width=True)
        st.caption('La reducción aplica solo a la fricción del fuste; se conservan los valores de resistencia por punta del capítulo 6. No se analiza arrastre negativo, cargas laterales ni pérdida de rigidez dinámica.')
    with b:
        st.subheader('FSL por profundidad')
        st.plotly_chart(fsl_fig(),use_container_width=True)
    st.markdown(f'**Eficiencia Converse–Labarre:** η = **{o["eta"]:.3f}** · **FS = 3.0** · caso original del informe: η = 0.883. La contribución por contacto entre la platea y el suelo se fija en **cero** siguiendo el capítulo 7.')
    st.warning('Las zonas 2–7 m y 10–14 m se retiran de la capacidad por fricción según el **criterio conservador utilizado en el informe**. La gráfica FSL contiene los valores publicados allí, no un nuevo análisis sísmico.')

with tabs[3]:
    st.subheader('Sensibilidad de la respuesta del grupo')
    eje=st.selectbox('Variable horizontal',options=['carga_piso','cp','diametro','ex','ey'],
         format_func=lambda x:{'carga_piso':'Carga por nivel (tnf/m²)','cp':'Coeficiente Cₚ','diametro':'Diámetro del pilote (m)','ex':'Excentricidad x (m)','ey':'Excentricidad y (m)'}[x])
    lims={'carga_piso':(.6,1.5),'cp':(.09,.18),'diametro':(.4,.65),'ex':(-.8,.8),'ey':(-2,2)}
    arr=np.linspace(*lims[eje],30)
    calcs=recalcular_sensibilidad(o,arr,eje)
    fig=make_subplots(specs=[[{'secondary_y':True}]])
    fig.add_trace(go.Scatter(x=arr,y=calcs[:,0],name='Asentamiento máximo (mm)',mode='lines',line=dict(color='#0ea5e9',width=3)),secondary_y=False)
    fig.add_trace(go.Scatter(x=arr,y=calcs[:,1]*100,name='Mayor utilización (%)',mode='lines',line=dict(color='#f97316',width=3)),secondary_y=True)
    fig.add_hline(y=100,line_dash='dash',line_color='#f97316',secondary_y=True)
    fig.update_yaxes(title_text='Asentamiento máximo (mm)',secondary_y=False)
    fig.update_yaxes(title_text='Utilización máxima (%)',secondary_y=True)
    fig.update_layout(height=430,legend=dict(orientation='h',y=-.25),margin=dict(l=5,r=5,b=5,t=15))
    st.plotly_chart(fig,use_container_width=True)
    st.subheader('Superficie 3D de sensibilidad: carga y coeficiente Cₚ')
    pvals=np.linspace(.7,1.35,20)
    cpvals=np.linspace(.09,.18,20)
    zz=np.empty((len(cpvals),len(pvals)))
    params=dict(o['entrada'])
    for i,c in enumerate(cpvals):
        for j,p in enumerate(pvals):
            params['cp']=float(c);params['carga_piso']=float(p)
            zz[i,j]=calcular(**params)['w_max']
    graf=go.Figure(go.Surface(x=pvals,y=cpvals,z=zz,colorscale='Viridis',
            colorbar=dict(title='ρmax (mm)'),hovertemplate='Carga nivel %{x:.2f}<br>Cp %{y:.3f}<br>ρmax %{z:.1f}mm<extra></extra>'))
    graf.update_layout(scene=dict(xaxis_title='tnf/m² por nivel',yaxis_title='Cₚ',zaxis_title='Asentamiento máx. (mm)'),
                        height=540,margin=dict(l=0,r=5,b=0,t=10))
    st.plotly_chart(graf,use_container_width=True)
    st.caption('Esta superficie proviene del modelo de interacción supuesto, no de ensayos de campo ni de una verificación estructural de la platea.')

with tabs[4]:
    st.subheader('IA entrenada con escenarios sintéticos del modelo del grupo completo')
    st.write('Se utiliza un modelo **HistGradientBoosting** como emulador del simulador físico. Predice dos salidas: asentamiento máximo y utilización del pilote más exigido. **No está entrenado con mediciones reales ni valida el diseño.**')
    path=Path(__file__).parent/'modelo_ia'/'modelo_entrenado.joblib'
    if path.exists():
        import joblib
        @st.cache_resource(show_spinner=False)
        def load_ia():return joblib.load(path)
        try:
            ia=load_ia()
            feat=np.array([[float(dis),diam,carga_piso,float(adicional),ex,ey,cp,float(perdida),rebland]])
            yp=ia['modelo'].predict(feat)[0]
        except Exception as exc:
            st.warning('No se puede cargar el modelo IA en este entorno. El análisis físico, el reparto de cargas y la animación 3D siguen funcionando. Verifica que Render instale scikit-learn==1.8.0 con el archivo requirements_navegador.txt.')
            st.caption(f'Detalle técnico: {type(exc).__name__}: {str(exc)[:160]}')
            ia=None
        if ia is not None:
            r1,r2=st.columns(2)
            with r1:
                st.metric('IA: asentamiento máximo',f'{yp[0]:.2f} mm',delta=f'{yp[0]-o["w_max"]:+.2f} mm vs cálculo',delta_color='off')
                st.metric('Modelo físico',f'{o["w_max"]:.2f} mm')
            with r2:
                st.metric('IA: mayor utilización',f'{yp[1]*100:.1f}%',delta=f'{(yp[1]-o["max_util"])*100:+.1f} puntos vs cálculo',delta_color='off')
                st.metric('Modelo físico',f'{o["max_util"]*100:.1f}%')
            m=ia['metricas']
            st.dataframe(pd.DataFrame(m),hide_index=True,use_container_width=True)
            st.caption(f'Muestra sintética: {ia["n_total"]:,} escenarios. Entrenamiento/prueba aleatoria sobre salidas simuladas. Un buen R² significa imitar al modelo de cálculo, **no** exactitud frente al comportamiento real.')
    else:st.error('No se encuentra el modelo IA. Verifica que hayas extraído todas las carpetas del ZIP.')
    st.markdown('**Cadena de trabajo**: datos del informe → modelo mecánico del grupo → variación de entradas → escenarios sintéticos → entrenamiento → contraste IA / modelo mecánico.')

with tabs[5]:
    st.subheader('¿Qué calcula y qué no calcula esta versión?')
    st.markdown('''
**Datos extraídos del informe final**

- Terreno: 6.00 × 16.70 m; platea: 0.60 m de espesor; 7 niveles × 1 tnf/m²; peso propio de platea 144.29 tnf; carga base 845.69 tnf.
- Pilotes excavados: 10 en 2×5; diámetro 0.50 m; longitud 16.00 m; ejes x = 1 y 5 m, ejes y = 1.35, 4.85, 8.35, 11.85 y 15.35 m.
- Aoki y Velloso: capacidad individual estática 468.86 tnf; reducida por licuefacción 363.43 tnf; FS 3; eficiencia geométrica Converse–Labarre ≈ 0.883.
- Caso de sensibilidad de asentamiento del grupo: **44.81 mm** para Cp=0.135, según tabla 25. La tabla indica un intervalo de 32.22 a 57.40 mm.

**Modelo numérico del conjunto**

- La platea se considera **rígida** con tres desplazamientos generalizados: descenso vertical y rotaciones pequeñas alrededor de dos ejes. En los diez apoyos, ρᵢ = ρ₀ + aₓ(xᵢ−3) + aᵧ(yᵢ−8.35).
- Los pilotes se representan mediante una **matriz de flexibilidad** `ρ = C Q`, que introduce acoplamiento entre asentamientos por distancia y una componente común de suelo profundo. Se calibra al asentamiento del caso de sensibilidad del informe.
- Se resuelve el **equilibrio** de fuerza axial y momentos generados por las excentricidades. Los pilotes no trabajan a tracción (se retiran apoyos negativos).
- Se estudia la reducción de capacidad por pérdida de fricción de las capas **2–7 y 10–14 m**, tal como aparece en el informe; **no** es una simulación temporal del sismo.

**Limitaciones críticas**

- El informe no presenta las **reacciones por columna ni el diseño estructural de la platea**. Las excentricidades y la retícula de 2×4 / 2×6 son escenarios académicos.
- Los módulos reales de deformación no están medidos. La matriz de interacción está calibrada con datos de sensibilidad, **no con ensayos de carga de grupo**; no verifica asentamientos admisibles según la E.050.
- No se calcula flexión, cortante, punzonamiento, acciones sísmicas laterales, momentos de pilotes, fricción negativa, evolución de licuefacción ni respuesta del mejoramiento con columnas de grava (Ø0.80 m, malla 1.70 m, ≈40 unidades reportadas).
- El reporte presenta un **FSL mínimo de 0.609**, tomado literalmente del capítulo 5; no se modificó el análisis de licuefacción. Para entrega definitiva es necesario revisar sensibilidad y consistencia de sus correlaciones.

**Verificación adicional pendiente:** la cabeza del pilote, la platea y las columnas necesitan un modelo estructural de interacción suelo-estructura y comprobaciones de resistencia y servicio mediante valores de campo.
''')
    st.warning('No usar para diseñar o ejecutar cimentaciones reales. Mostrar como simulación académica de sensibilidad y reparto de carga del conjunto completo.')
    st.code('Archivo fuente: Informe_Final_Cimentaciones_Pilotes_Excavados.VF.docx\nCapítulos de origen: 4 (SPT), 5 (licuación), 6 (pilotes), 7 (platea pilotada), 8 (mejoramiento).',language='text')

st.divider()
st.caption('GeoPilotes IA · Grupo 2 · Caso académico basado en el informe final entregado. Construcción y seguridad estructural: sin validación.')
