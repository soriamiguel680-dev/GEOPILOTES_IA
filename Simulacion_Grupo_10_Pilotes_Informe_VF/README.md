# GeoPilotes IA — Platea pilotada completa (Grupo 2, UPC)

Aplicación **interactiva** basada en `Informe_Final_Cimentaciones_Pilotes_Excavados.VF.docx` (noviembre de 2026), capítulos 4–8. El caso de referencia es el del informe actual, **10 pilotes excavados 2 × 5**, no la entrega anterior de 12 pilotes.

## Qué muestra

- **Modelo 3D** de la platea 6 × 16.70 × 0.60 m y los diez pilotes excavados de Ø0.50 m y 16 m, con desplazamientos exagerados para ver su forma.
- **Reparto de carga** por pilote, con cargas excéntricas, asentamiento de cada cabeza, carga máxima y comparación con capacidad preliminar.
- Comparación de capacidad **estática** versus pérdida conservadora de fricción en los estratos con licuefacción (2–7 y 10–14 m). Perfil FSL del informe.
- **Sensibilidad 2D y superficie 3D** de carga, asentamiento y utilización. CSV de resultados.
- **IA HistGradientBoosting** entrenada con escenarios **sintéticos**, que predice asentamiento máximo y utilización máxima. La IA reproduce el modelo; **no está validada con datos de campo**.

## Ejecutar en Windows

1. Descarga ZIP y haz clic derecho → **Extraer todos**.
2. Entra a la carpeta extraída `Simulacion_Grupo_10_Pilotes_Informe_VF`.
3. Haz doble clic en `ABRIR_EN_WINDOWS.bat`. Debes tener Python 3.11 o posterior e internet en el primer arranque.
4. Si la aplicación no abre por sí sola, visita **http://localhost:8501** en el mismo PC. **Mantén CMD abierto.**
5. Para detenerla, presiona **Ctrl+C** en CMD.

Si Windows no encuentra Python, instala Python 3.11 o posterior y activa la opción de incluirlo en PATH. Si pide correo de Streamlit, déjalo vacío y presiona Enter.

## Publicar para compartir con compañeros (Render)

Los enlaces `localhost` **no** funcionan en celulares o computadoras ajenas. Para obtener una dirección pública:

1. Crea un repositorio nuevo en GitHub, evitando subir archivos privados. El contenido de esta carpeta debe quedar en la raíz (archivos `app.py`, `modelo_grupo.py`, `servidor_publico.py`, `requirements_navegador.txt` y las carpetas `modelo_ia`, `datos_base`, `graficas`). No subas el ZIP como único archivo.
2. En Render: **New → Web Service → Git Provider**, conecta el repositorio.
3. Selecciona `Python`, rama principal y un plan **Free si está disponible**.
4. **Root Directory:** déjalo vacío si los archivos están en la raíz; si GitHub creó una carpeta contenedora, escribe exactamente su nombre.
5. **Build Command:** `pip install -r requirements_navegador.txt`
6. **Start Command:** `python servidor_publico.py`
7. Despliega. Comparte con el grupo la dirección `https://...onrender.com` que Render asigne tras indicar `Live`.

La modalidad gratuita puede entrar en reposo; la carga inicial al despertar puede tardar. El enlace es público si el servicio se publica públicamente.

## Escenario base y controles

| Parámetro del informe | Valor |
|---|---:|
| Frente × fondo | 6.00 × 16.70 m = 100.20 m² |
| Platea | espesor 0.60 m; peso 144.288 tnf |
| Superestructura | 7 niveles × 1.00 tnf/m² = 701.4 tnf |
| Carga de servicio total | 845.688 tnf |
| Grupo | 10 pilotes perforados, 2 × 5, ejes x = 1 y 5 m, y = 1.35 a 15.35 m |
| Pilote individual | Ø0.50 m, L=16.00 m |
| η Converse–Labarre | ≈0.883 |
| Aoki y Velloso Qúlt estática | 468.86 tnf/pilote |
| Aoki y Velloso Qúlt reducida | 363.43 tnf/pilote |
| FS / Qadm total reducida | 3 / ≈1,069.2 tnf |
| Tabla 25, Cp=0.135 | Sensibilidad Sgrupo≈44.81 mm |

**Advertencia:** la respuesta de cargas por pilote bajo una platea rígida puede no ser uniforme. El informe calcula 84.57 tnf por pilote con reparto tributario simple; esta simulación añade interacción supuesta, por lo que las reacciones individuales cambian. Esto no prueba que las cargas reales se comporten así.

## Modelo mecánico y límites

Se emplea la aproximación lineal `ρ = C Q` de compatibilidad de asentamientos entre las cabezas de pilotes y una placa **infinitamente rígida**; se resuelven los 3 grados de libertad (descenso y 2 giros), equilibrio de fuerzas y momentos, y contacto solo a compresión. La matriz C tiene una parte individual, interacción espacial decreciente con la distancia y un término común del estrato profundo. Los coeficientes se **calibraron** para reproducir el ejemplo de asentamiento de la tabla 25 del informe en condiciones simétricas. La variación con Cp, D, cargas y rigidez es una **hipótesis de sensibilidad, no una correlación verificada en campo**.

Las capacidades se reescalan con área de punta (D²) y perímetro (D) desde los **valores originales del informe**. La eficiencia se calcula con Converse–Labarre. Los tramos de pérdida por licuefacción se dejan constantes como en capítulo 6.8 y 7; no se recalcula dinámica sísmica ni mejora del suelo al mover un deslizador. La carga de la platea se contabiliza; el aporte directo platea–suelo se fija en cero como en capítulo 7.

**No modela** flexión, cortante y punzonamiento de la platea; deformación lateral del suelo/pilotes; momento, cortante o torsión de pilotes; interacción dinámica completa; fricción negativa; interacción con colindantes; eficacia comprobada de columnas de grava; ni verificación reglamentaria real del estado límite de servicio. Requiere módulos medidos, reacciones de columnas y modelado estructural para verificaciones reales.

## Archivos del proyecto

- `app.py`: interfaz Streamlit y figuras interactivas.
- `modelo_grupo.py`: cálculo mecánico de interacción, carga y capacidad del grupo.
- `entrenar_ia.py`: entrenamiento de la IA desde casos sintéticos.
- `modelo_ia/modelo_entrenado.joblib`: IA ya entrenada.
- `datos_base/escenarios_sinteticos.csv` y `datos_base/metricas_ia.csv`: entrenamiento y validación sobre datos generados.
- `verificar_modelo.py`: pruebas contra datos del informe y equilibrio.
- `servidor_publico.py`: arranque para Render.
- `ABRIR_EN_WINDOWS.bat`: arranque para Windows.
- `graficas/vista_previa.png`: esquema de vista previa.

### Para la exposición

1. Mostrar el caso base, reconocer **10 pilotes, 845.69 tnf, 1,069.2 tnf admisibles**.
2. Mostrar 3D y planta: observar cargas de extremos e interiores, descendimiento y deformación exagerada.
3. Mover excentricidad: explicar momento y reparto de cargas entre pilotes.
4. Mostrar *Estática íntegra* y luego *Pérdida por licuefacción*: cambia capacidad; el efecto de rigidez requiere hipótesis independiente.
5. Cambiar Cp o carga: ver sensibilidad 2D y 3D.
6. Ir a IA: comparar predicción y solución del modelo; reconocer que se entrenó con simulaciones, no con ensayos reales.

**Uso:** académico ilustrativo. **Prohibido usar como cálculo de cimentación para obra real sin diseño, exploración y revisión profesional.**
