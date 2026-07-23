# Reporte EDA - Operación Dino Crash 
**Analista:** [Emiliano Díaz Curiel / 22121369]

### Bloque 1. ¿Qué dataset necesitamos?

- **P1**: ¿Morirá en el siguiente frame? / Un frame de una partida.
- **P2**: ¿Cuántos puntos alcanzará esta partida al morir? / Una partida completa.
- **P3**: ¿Qué tipo de obstáculo viene próximo? / Un frame o un evento.

## 1. Problema y dataset (Misión 1)

### P1 - Muerte en el siguiente frame
- Variable Objetivo (Y): **Binaria**
- Variables de Entrada: Promedio de puntos, Distancia al siguiente obstáculo, Tamaño del obstáculo, Posición Vertical del dino, Velocidad del juego.
- Granuralidad: Se necesita un frame cada 16ms.
- Tamaño mínimo razonable: 
- Riesgo si el dataset está mal definido 

### P2 - Puntos alcanzados 
- Variable Objetivo (Y): **Numérica**
- Variables de Entrada:
- Granuralidad:
- Tamaño mínimo razonable:
- Riesgo si el dataset está mal definido:
  
### P3 - Tipo de obstáculo próximo
- Variable Objetivo (Y): **Categórica**
- Variables de Entrada: Distancia alcanzada, 
- Granuralidad: Se necesita un resumen por partida.
- Tamaño mínimo razonable: Para confiar en el dataset, solo es necesario una partida.
- Riesgo si el dataset está mal definido. 

## 2. Diccionario de datos (Misión 2)


## 3. Checklist EDA (Misión 3)

### 1. Preguntas checklist

**1.  ¿Hay fugas de información (leakage)?**  

- Sí. Si el dataset incluye información del futuro, entonces hay leakage. Por ejemplo, usar la distancia al obstáculo en el siguiente frame, el estado de muerte en t+1 o variables calculadas a partir de eventos posteriores a la predicción.

**2. ¿Variables correlacionadas?**  

- Sí. En el juego, score y time_ms suelen estar fuertemente correlacionadas: a mayor tiempo de juego, normalmente mayor score. Esto puede generar redundancia entre variables.

**3. ¿Outliers?**

- Sí. Se pueden encontrar valores anómalos como dist_obstacle negativo, saltos imposibles (por ejemplo, cambios de altura o velocidad vertical no coherentes con la física del juego) o cambios bruscos de posición que no deberían ocurrir.
  
**8. ¿Datos i.i.d?**

- 

### 3. Ejemplo de data leakage usando score o time_ms en P1.


## 4. Interpretación de resúmenes (Misión 4)

## 5. Elección de modelo (Misiones 5-6)

## Síntesis