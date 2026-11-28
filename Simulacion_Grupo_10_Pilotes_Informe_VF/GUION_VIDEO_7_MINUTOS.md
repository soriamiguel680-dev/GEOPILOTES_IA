# Guion sugerido — demostración de GeoPilotes IA (máximo 7 minutos)

**0:00–0:45. Introducción.** Mostrar informe final del Grupo 2. La edificación multifamiliar de siete niveles ocupa 6 × 16.70 m. La propuesta del capítulo 7 es una platea de 0.60 m sobre diez pilotes excavados de 0.50 m y 16 m, distribuidos 2 × 5.

**0:45–1:40. Datos de cálculo.** Mostrar la interfaz. Carga total 845.69 tnf (701.40 de la edificación + 144.29 de la platea). Explicar que Aoki y Velloso entrega la capacidad individual adoptada. El efecto de licuefacción reduce la fricción de los estratos indicados en el informe.

**1:40–2:40. Modelo 3D del grupo.** Rotar, acercar y alejar la platea con el mouse. Enseñar los diez pilotes y el estrato de apoyo a 16 m. Usar el deslizador «Carga aplicada en la visualización» de 0 a 100 %. Decir que la deformación vertical está exagerada y la platea se supone rígida: no representa la deformación de flexión de la platea.

**2:40–3:40. Distribución de carga.** Ir a «Reparto de carga». Comparar Q_i de extremos y centrales. Modificar la excentricidad en x o y y mostrar cómo cambian las reacciones y asentamientos. Contrastar con la hipótesis uniforme del informe de 84.57 tnf por pilote.

**3:40–4:40. Licuefacción.** Mostrar condición «Estática íntegra» y «Con pérdida por licuefacción»: Qadm de grupo ≈ 1379 y 1069 tnf en el escenario base, respectivamente. Señalar FSL del informe en su sección 5. Decir explícitamente que se modela pérdida de capacidad por fricción, no historia temporal del terremoto ni momento flector de pilotes.

**4:40–5:45. Sensibilidad 2D y 3D.** Cambiar carga por nivel, Cp o diámetro. Mostrar líneas de asentamiento y utilización y la superficie 3D. Aclarar que son resultados de una formulación simplificada calibrada al escenario de sensibilidad del informe.

**5:45–6:30. IA.** Mostrar R² y error absoluto de prueba con escenarios sintéticos. Comparar resultados de IA y modelo numérico. Indicar que la IA aprende una función de simulador y no sustituye un estudio de mecánica de suelos ni una prueba de carga.

**6:30–7:00. Conclusiones y limitaciones.** La capacidad reducida agregada estimada del grupo supera la carga base bajo los supuestos. El asentamiento del grupo está sujeto a rigideces supuestas, faltan reacciones estructurales y módulos medidos, y no se han verificado flexión/punzonamiento o respuesta sísmica lateral. Finalizar sin afirmar que es diseño constructivo aprobado.

**Nota:** abrir previamente la app y comprobar que las librerías y el modelo IA estén cargados; usar grabación de pantalla. Para compartir un enlace público usar Render; localhost no funciona fuera del PC local.
