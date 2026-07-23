# Reporte EDA — Operación Cuatro Frentes
**Analista:** Emiliano Díaz Curiel / 22121369

## Misión 1 — Semáforo Académico
- **Pregunta de negocio:** ¿En qué nivel de riesgo de reprobación (bajo, medio o alto) se encuentra cada alumno al cierre del parcial?
  
- **Tipo de problema propuesto:** Clasificar (multiclase) — `riesgo` toma solo 3 valores discretos y no ordenables numéricamente por sí mismos (verde, amarillo, rojo). No es un número que se pueda promediar, es una etiqueta, por lo que corresponde a un modelo de clasificación.
  
- **Y / forma de Y:** `riesgo` (categórica, 3 clases: verde / amarillo / rojo).
  
- **X (mínimo 5):**
  - `asistencia_pct` — a menor asistencia, menor exposición al contenido y mayor riesgo observado.
  - `tareas_entregadas` — refleja constancia y compromiso con el curso.
  - `promedio_parciales` — mide desempeño académico directo, muy relacionado con el riesgo final.
  - `horas_plataforma` — proxy de involucramiento/estudio fuera de clase.
  - `reprobadas_previas` — historial académico, fuerte predictor de riesgo futuro.
  
- **EDA - patrones:**
- 
  - Patrón 1: a menor `asistencia_pct` y `promedio_parciales`, mayor riesgo. Las medias bajan de forma escalonada: asistencia 91% (verde) → 76% (amarillo) → 52% (rojo); promedio 8.4 → 6.8 → 5.0.
  - Patrón 2: `reprobadas_previas` crece fuertemente con el riesgo, sugiriendo que el historial académico es uno de los predictores más fuertes.
  
- **Distribución de Y:** 40% verde / 35% amarillo / 25% rojo (N=300) 
  
- **Fuga de información:** No se debe usar la calificación final del curso como X, porque es prácticamente el resultado que el semáforo intenta anticipar — se conoce solo al cierre, después de que la predicción ya debería haberse hecho, y prácticamente define el riesgo por definición.
  
- **Métricas coherentes con mi tipo:** Accuracy balanceada (por si hay desbalance leve), F1 por clase y matriz de confusión para ver hacia dónde se confunden las clases vecinas (verde↔amarillo, amarillo↔rojo).
  
- **Propuesta post-EDA:** Árbol de decisión o Random Forest multiclase (maneja bien variables numéricas y categóricas mezcladas, y relaciones no necesariamente lineales). Condición: que cada clase tenga suficientes muestras representativas y que no se incluya ninguna variable capturada después del cierre del parcial (evitar leakage).

## Misión 2 — Alerta de Churn
- **Pregunta de negocio:** ¿Qué alumnos tienen alta probabilidad de abandonar la materia a mitad de semestre?
  
- **Tipo propuesto:** Clasificar (binaria) — `abandona` es una variable 0/1, un evento que ocurre o no ocurre.
  
- **Distribución de Y e implicaciones:** 86% (0, permanece) / 14% (1, abandona) sobre N=500 → 70 casos positivos. Está fuertemente desbalanceada. Esto implica que un modelo "tonto" que siempre prediga "no abandona" ya tendría 86% de accuracy sin ser útil — por eso reportar "86% de aciertos" sin más contexto sería engañoso; hay que mirar métricas enfocadas en la clase minoritaria (recall/F1 de `abandona=1`), no accuracy global.
  
- **Tratamiento de NA:** `calif_actividad_1` tiene muchos NA que, según la tabla de pistas, están fuertemente asociados a `abandona=1` (probablemente porque el alumno nunca hizo la actividad). El missingness en sí es señal, no ruido. Tratamiento sugerido: crear una bandera `tiene_calif` (1/0) para preservar esa señal, más una imputación simple (mediana o 0) para la calificación en sí, o bien usar un modelo que tolere NA nativamente (árboles).
  
- **3 preguntas EDA elegidas:**
  - *¿Cómo está distribuida Y?* 86/14, fuerte desbalance (detallado arriba).
  - *¿Hay outliers en `dias_sin_login`?* Valores de 18–30 días se ven como una cola alta frente a los 1–6 días de quienes permanecen; más que errores, parecen casos reales y son justamente la señal más fuerte de abandono.
  - *¿Los casos `abandona=1` se concentran en alumnos que trabajan?* Según la tabla de pistas la relación es débil–moderada: hay algo más de abandono entre quienes trabajan, pero no es el patrón dominante (los patrones fuertes son `dias_sin_login` y `avance_contenido_pct`).
  
- **Métricas y costo de error:** Priorizar recall de la clase `abandona=1` (un falso negativo — no detectar a quien va a abandonar — cuesta más que un falso positivo, ya que contactar a un alumno que no iba a abandonar es barato). Complementar con F1 y AUC-PR (más informativa que AUC-ROC cuando hay desbalance fuerte).
  
- **Modelo propuesto:** Árbol de decisión o regresión logística con ponderación de clases (`class_weight` balanceado), o Random Forest. Condición: manejo explícito del desbalance y de los NA antes de entrenar.

**Comparación con Misión 1:** en ambas Y es categórica, pero M1 es multiclase (3 niveles, relativamente balanceada) mientras M2 es binaria y con fuerte desbalance. En las dos el EDA debe revisar outliers/faltantes y comparar medias de variables de comportamiento (asistencia/avance) entre clases, pero en M2 el manejo del desbalance de clases es un tema central que en M1 no lo es tanto.

## Misión 3 — Pronóstico de Puntaje
- **Pregunta de negocio:** ¿Qué calificación final (escala 0–100) obtendrá el alumno según su desempeño durante el curso?
  
- **Tipo propuesto:** Predecir (regresión) — `calificacion_final` es un número continuo en 0–100, no una etiqueta de categoría; tiene sentido promediarlo, restarlo, interpolarlo.
  
- **Y / X:** Y = `calificacion_final`. X (≥4): `promedio_tareas`, `examen_1`, `examen_2`, `asistencia_pct`, `horas_estudio_sem`. Según las observaciones del analista previo, `examen_1` y `examen_2` son las que parecen más relacionadas con Y (correlación ~0.85 con `calificacion_final`).
  
- **Qué se gana/pierde si se convierte a aprobado/reprobado:** Se gana simplicidad e interpretabilidad — una decisión binaria clara y fácil de accionar (intervenir o no). Se pierde granularidad: ya no se distingue un alumno que raspa el aprobado de uno sobresaliente, se pierde información valiosa para becas/cuadros de honor, y el umbral de aprobación es arbitrario, ocultando casos que están justo en la frontera y que en realidad necesitan atención similar.
  
- **Outliers / errores de captura:** La media (73) y mediana (74) de `calificacion_final` están cercanas, sin sesgo fuerte en el conjunto general. Pero `horas_estudio_sem` sí muestra sesgo: media 5.5 vs mediana 5, con cola derecha (algunos reportan 20–25 h), lo que sugiere outliers o auto-reporte poco confiable que conviene revisar antes de usarla como predictor. Además, las 3 filas con `calificacion_final > 100` son errores de captura evidentes (la escala es 0–100): deben corregirse (tope a 100) si se puede verificar el dato real, o eliminarse si no, y revisar el proceso de captura para evitar que se repita.
  
- **Métricas (2):** MAE (error promedio en puntos de calificación, fácil de interpretar para el mando) y RMSE (penaliza más los errores grandes, útil si interesa evitar predicciones muy alejadas del valor real).
  
- **Modelo propuesto:** Si al graficar `examen_1` vs `calificacion_final` la relación se ve casi como una línea recta, una regresión lineal simple/múltiple encajaría bien; si se viera en "escalones" (saltos discretos), un árbol de decisión de regresión captura mejor esos patrones no lineales.

**Comparación con Misión 1:** En M1, Y es una etiqueta categórica de 3 niveles y el EDA se centra en comparar medias entre grupos; en M3, Y es un número continuo y el EDA se centra en correlaciones lineales, outliers numéricos y errores de captura en la propia variable objetivo.

## Misión 4 — Tiempo de Estudio
- **Pregunta de negocio:** ¿Cuántas horas adicionales de estudio necesita un alumno para dominar el tema?
  
- **Tipo propuesto:** Predecir (regresión) — `horas_adicionales` es un número continuo (2.0, 18.0, 35.0…), no una categoría fija.
  
- **Hipótesis dificultad:** a mayor `tema_dificultad`, mayor `horas_adicionales` promedio: baja = 3.2 h, media = 7.8 h, alta = 16.5 h. La relación es creciente y consistente (las medianas siguen el mismo patrón: 2.5 → 7.0 → 14.0), lo que refuerza que la dificultad del tema es un predictor fuerte.
  
- **Inspección de categorías:** Para `tema_dificultad` y `dispositivo` se revisarían tablas de frecuencia (conteo por categoría, para detectar categorías raras o desbalanceadas) y boxplots de `horas_adicionales` por cada nivel, para confirmar visualmente si separan bien el objetivo; también valdría la pena cruzar `dispositivo` con `ejercicios_correctos_pct` para ver si el dispositivo se relaciona con el desempeño o es solo ruido.
  
- **Cola larga (>40 h, 3%):** Antes de decidir, revisar si esos casos son consistentes con el resto de las variables (por ejemplo, `pretest_score` muy bajo + `tema_dificultad` alta), lo cual los haría casos reales y no errores. Si son consistentes, conservarlos: representan justo a los alumnos que más necesitan apoyo, que es el foco del negocio; borrarlos solo por ser pocos (3%) sesgaría el modelo hacia ignorar a quien más ayuda requiere.
  
- **Alternativa de binarizar Y:** Definir "tutoría intensiva: sí/no" con umbral en 15 h tendría sentido si el objetivo real de negocio es solo decidir una acción operativa simple (asignar o no tutoría intensiva), simplificando la comunicación con el equipo de tutoría. Se pierde la magnitud exacta de horas necesarias, que es útil para planear agenda, carga de trabajo y presupuesto de tutores con más precisión.
  
- **Métricas y modelo + 2 chequeos EDA:**
  - Métricas: MAE y RMSE (error en horas, directamente interpretable); opcionalmente MAPE si interesa el error relativo (ej. importa más el error en un caso de 2h que en uno de 30h).
  - Modelo: árbol de decisión de regresión (o regresión lineal múltiple como línea base), dado que la relación con `tema_dificultad` sugiere posibles escalones/no linealidad.
  - Chequeo EDA 1: confirmar que la relación dificultad→horas se sostiene con más datos (no es artefacto de la muestra pequeña de 12 filas).
  - Chequeo EDA 2: revisar la correlación entre `pretest_score` y `ejercicios_correctos_pct` (ambas parecen ir juntas) para descartar redundancia antes de meter las dos al modelo.

## Síntesis:
1. Tabla resumen de mis cuatro propuestas de tipo:

| Misión | Tipo propuesto |
|---|---|
| 1 — Semáforo Académico | Clasificar (multiclase) |
| 2 — Alerta de Churn | Clasificar (binaria) |
| 3 — Pronóstico de Puntaje | Predecir (regresión) |
| 4 — Tiempo de Estudio | Predecir (regresión) |

2. **Pista usada:** en las Misiones 1 y 2, Y es una variable discreta con un conjunto fijo y pequeño de valores posibles (verde/amarillo/rojo; 0/1), lo que apunta a clasificación; en las Misiones 3 y 4, Y es un número continuo que admite cualquier valor dentro de un rango (calificación 0–100, horas variables), lo que apunta a predicción/regresión.
   
3. **Frase final:** "El tipo de problema se deduce de la pregunta y de Y porque la forma de la variable objetivo —si es una etiqueta discreta o un número continuo— determina qué puede responder el modelo, y elegir mal esa forma lleva a elegir mal la métrica y a construir un modelo que no responde la pregunta de negocio real."