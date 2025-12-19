# 📊 Guía Visual de Gráficas Generadas

## Sistema de Procesamiento de Imágenes - Explicación de Visualizaciones

---

## 🎯 Resumen Ejecutivo

**Cada técnica genera automáticamente 3 archivos por imagen:**

1. 🖼️ **Imagen procesada** (`imagen_*.png`) - Resultado visual
2. 📄 **Archivo de métricas** (`metricas_*.txt`) - Datos numéricos detallados
3. 📊 **Visualización comparativa** (`visualizacion_*.png`) - Gráfica completa de 4-6 paneles

---

## 📐 Estructura de las Visualizaciones

### Diseño General (6 Paneles)

```
┌─────────────────────┬─────────────────────┬─────────────────────┐
│  PANEL 1            │  PANEL 2            │  PANEL 3            │
│  Curva Matemática   │  Imagen Original    │  Imagen Procesada   │
│  (Función de        │  (Entrada)          │  (Resultado)        │
│   Transformación)   │                     │                     │
├─────────────────────┼─────────────────────┼─────────────────────┤
│  PANEL 4            │  PANEL 5            │  PANEL 6            │
│  Histogramas        │  Diferencia         │  Tabla de           │
│  Comparativos       │  Absoluta           │  Métricas           │
│  (Original vs Proc) │  (Cambios visuales) │  (SSIM, SNR, etc.)  │
└─────────────────────┴─────────────────────┴─────────────────────┘
```

---

## 🔍 Descripción Detallada de Cada Panel

### Panel 1: Curva de Transformación Matemática

**Contenido:**
- Gráfica de la función matemática aplicada
- Eje X: Intensidad de entrada (0-1 ó 0-255)
- Eje Y: Intensidad de salida después de transformación

**Ejemplos por técnica:**

| Técnica | Curva Mostrada |
|---------|----------------|
| **Gamma** | s = r^γ (exponencial) |
| **Log** | s = c·log(1+r) (logarítmica) |
| **Lineal** | s = (r-min)/(max-min) (línea recta) |
| **Sigmoide** | s = a/(1+(K/r)^e) (curva S) |
| **Negativo** | s = 255-r (línea diagonal inversa) |
| **Ecualización** | CDF acumulada (escalera) |

**¿Qué interpretar?**
- Pendiente → Qué tan drástica es la transformación
- Regiones con mayor pendiente → Mayor cambio de contraste
- Curvas suaves → Transformación gradual
- Curvas abruptas → Cambios bruscos de intensidad

---

### Panel 2: Imagen Original

**Contenido:**
- Imagen de entrada en escala de grises
- Colorbar lateral (escala 0-1 ó 0-255)
- Título con rango dinámico

**Información visual:**
- Distribución de intensidades
- Regiones oscuras/claras
- Contraste general
- Presencia de áreas saturadas

---

### Panel 3: Imagen Procesada

**Contenido:**
- Resultado de aplicar la técnica
- Mismo colorbar que Panel 2 para comparación
- Título con nuevo rango dinámico

**¿Qué buscar?**
- ✅ Mejora de contraste (más detalle visible)
- ✅ Regiones oscuras más visibles (gamma<1, log)
- ✅ Distribución más uniforme (ecualización)
- ⚠️ Sobre-saturación (pérdida de detalles)
- ⚠️ Ruido amplificado

---

### Panel 4: Histogramas Comparativos

**Contenido:**
- Histograma original (línea azul/negra)
- Histograma procesado (línea roja)
- Eje X: Intensidad (0-255 ó 0-1)
- Eje Y: Frecuencia normalizada

**Interpretación:**

| Cambio en Histograma | Significado |
|----------------------|-------------|
| **Desplazamiento hacia derecha** | Imagen más clara |
| **Desplazamiento hacia izquierda** | Imagen más oscura |
| **Ensanchamiento** | Mayor contraste |
| **Aplanamiento** | Menor contraste |
| **Distribución uniforme** | Ecualización exitosa |
| **Picos concentrados** | Imagen poco contrastada |

**Ejemplos:**
- **Original:** Pico estrecho en [0, 0.3] → Imagen muy oscura
- **Gamma γ=0.3:** Pico se desplaza a [0.4, 0.7] → Imagen aclarada
- **Ecualización:** Distribución plana → Contraste maximizado

---

### Panel 5: Diferencia Absoluta

**Contenido:**
- |Imagen_procesada - Imagen_original|
- Colormap (típicamente "hot" o "viridis")
- Áreas brillantes = Grandes cambios
- Áreas oscuras = Pocos cambios

**¿Qué muestra?**
- Regiones más afectadas por la transformación
- Validación visual de cambios locales
- Detección de artefactos o ruido amplificado

**Interpretación:**
- 🔴 Rojo/Amarillo intenso → Cambios significativos
- 🔵 Azul/Negro → Cambios mínimos
- ✅ Cambios uniformes → Transformación suave
- ⚠️ Cambios erráticos → Posible ruido

---

### Panel 6: Tabla de Métricas

**Contenido:**
Tabla de texto con valores numéricos clave:

```
MÉTRICAS DE CALIDAD
==============================

SSIM: 0.8500
SNR: 15.32 dB

Entropía:
  Original: 6.2450
  Procesada: 6.8120
  Cambio: +9.08%

Desviación estándar:
  Original: 0.1234
  Procesada: 0.1856
  Cambio: +50.4%

Rango dinámico:
  Original: [0.00, 0.30]
  Procesado: [0.00, 1.00]
```

---

## 📈 Guía de Interpretación de Métricas

### 1. SSIM (Structural Similarity Index)

**Rango:** 0 a 1 (1 = idénticas)

| Valor SSIM | Interpretación | Recomendación |
|------------|----------------|---------------|
| 0.95 - 1.00 | Muy similar, cambios mínimos | ⚠️ Quizás poca mejora |
| 0.80 - 0.95 | Similar, cambios moderados | ✅ Ideal (mejora preservando estructura) |
| 0.50 - 0.80 | Cambios significativos | ⚠️ Verificar que mejora sea deseable |
| 0.00 - 0.50 | Muy diferente | ⚠️ Posible sobre-procesamiento |
| < 0.00 | Correlación negativa | 🔴 Transformación inversa (negativo) |

**Ejemplos del sistema:**
- Estiramiento No Lineal: SSIM ≈ 0.88 → Buena mejora
- Transformación Negativa: SSIM ≈ 0.10 → Esperado (inversión)

---

### 2. SNR (Signal-to-Noise Ratio)

**Rango:** -∞ a +∞ dB (mayor es mejor)

| Valor SNR | Interpretación | Calidad |
|-----------|----------------|---------|
| > 20 dB | Excelente | ✅ Muy poca distorsión |
| 10-20 dB | Buena | ✅ Distorsión mínima |
| 5-10 dB | Aceptable | ⚠️ Distorsión notable |
| 0-5 dB | Baja | ⚠️ Mucha distorsión |
| < 0 dB | Ruido > Señal | 🔴 Imagen degradada o inversión |

**Nota:** SNR negativo es **normal** en transformación negativa (inversión reversible).

---

### 3. PSNR (Peak Signal-to-Noise Ratio)

**Rango:** 0 a +∞ dB (mayor es mejor)

| Valor PSNR | Calidad de Imagen |
|------------|-------------------|
| > 40 dB | Excelente (imperceptible) |
| 30-40 dB | Buena (distorsión muy leve) |
| 20-30 dB | Aceptable (distorsión visible) |
| < 20 dB | Pobre (muy degradada) |

---

### 4. Entropía

**Rango:** 0 a 8 bits (para imágenes de 8 bits)

**Significado:**
- **Baja entropía (< 4):** Imagen simple, pocos detalles, uniforme
- **Media entropía (4-6):** Imagen típica con detalles moderados
- **Alta entropía (> 6):** Imagen compleja, muchos detalles, texturizada

**Cambios:**
- **Δ Entropía > 0:** Imagen más compleja/detallada después de procesamiento
- **Δ Entropía < 0:** Imagen más simple/uniforme (puede indicar pérdida de detalle)

**Ejemplo:**
```
Original: 5.23 bits
Procesada: 6.45 bits → +23% más compleja (ecualización revela detalles)
```

---

### 5. Desviación Estándar (σ)

**Significado:** Medida de contraste

| Valor σ | Contraste |
|---------|-----------|
| < 0.05 | Muy bajo contraste (imagen plana) |
| 0.05-0.15 | Contraste moderado |
| 0.15-0.25 | Buen contraste |
| > 0.25 | Alto contraste |

**Cambios:**
- **Δσ > 0:** Contraste mejorado ✅
- **Δσ < 0:** Contraste reducido ⚠️

---

### 6. Rango Dinámico

**Formato:** [min, max]

**Ejemplos:**

| Rango | Diagnóstico | Acción Recomendada |
|-------|-------------|---------------------|
| [0.20, 0.40] | Sub-utilizado (muy comprimido) | Estiramiento lineal |
| [0.00, 0.30] | Imagen muy oscura | Gamma < 1 o Log |
| [0.70, 1.00] | Imagen muy clara | Gamma > 1 |
| [0.00, 1.00] | Óptimo (rango completo) | ✅ Bien expuesto |

---

## 🎨 Ejemplos de Interpretación por Técnica

### Corrección Gamma (γ = 0.3)

**Gráfica esperada:**
- Panel 1: Curva cóncava hacia arriba (potencia < 1)
- Panel 2: Imagen oscura concentrada en bajos valores
- Panel 3: Imagen aclarada con detalles visibles
- Panel 4: Histograma desplazado a la derecha
- Panel 6: Δσ positivo (contraste mejorado)

**Métricas típicas:**
- SSIM: 0.85-0.95 (preserva estructura)
- SNR: 10-20 dB (buena calidad)
- Δ Entropía: +5% a +15%

---

### Transformación Logarítmica

**Gráfica esperada:**
- Panel 1: Curva logarítmica (crece rápido al inicio, lento al final)
- Panel 2: Imagen con alto rango dinámico (HDR)
- Panel 3: Detalles oscuros visibles, altas luces comprimidas
- Panel 4: Pico en bajos valores se expande
- Panel 5: Mayor diferencia en regiones oscuras

**Métricas típicas:**
- SSIM: 0.75-0.90
- SNR: 5-15 dB
- Δ Entropía: +10% a +30% (revela detalles ocultos)

---

### Ecualización de Histograma

**Gráfica esperada:**
- Panel 1: Función CDF (escalera acumulativa)
- Panel 2: Imagen con bajo contraste
- Panel 3: Imagen con contraste dramáticamente mejorado
- Panel 4: Histograma aplanado/distribuido uniformemente
- Panel 6: Δσ muy positivo

**Métricas típicas:**
- SSIM: 0.60-0.85 (cambio notable pero controlado)
- SNR: Variable (puede introducir ruido)
- Δ Entropía: +20% a +50% (mayor complejidad)

---

### Estiramiento Lineal

**Gráfica esperada:**
- Panel 1: Línea recta diagonal
- Panel 2: Imagen con rango comprimido [0.1, 0.4]
- Panel 3: Imagen expandida a [0, 1]
- Panel 4: Histograma "estirado" a lo ancho
- Panel 5: Cambios uniformes en toda la imagen

**Métricas típicas:**
- SSIM: 0.90-0.98 (preserva relaciones)
- SNR: 15-25 dB (alta calidad)
- Δσ: +50% a +200% (contraste ampliado linealmente)

---

### Estiramiento No Lineal (Sigmoide)

**Gráfica esperada:**
- Panel 1: Curva S (sigmoide)
- Panel 2: Imagen con contraste pobre en rango medio
- Panel 3: Medios tonos realzados, extremos comprimidos
- Panel 4: Histograma con pico central expandido
- Panel 5: Mayor cambio en intensidades medias

**Métricas típicas:**
- SSIM: 0.80-0.90
- SNR: 0-15 dB
- Δσ: +40% a +70%

---

### Transformación Negativa

**Gráfica esperada:**
- Panel 1: Línea diagonal inversa (pendiente negativa)
- Panel 2: Imagen cualquiera
- Panel 3: Negativo fotográfico (claro↔oscuro invertido)
- Panel 4: Histograma invertido horizontalmente
- Panel 5: Diferencia uniforme (inversión completa)

**Métricas típicas:**
- SSIM: -0.10 a +0.20 (baja, esperado para inversión)
- SNR: -5 a -25 dB (negativo esperado)
- Δσ: ≈ 0 (preserva contraste)
- Δ Entropía: ≈ 0 (reversible)

---

## 🚦 Señales de Alerta en las Gráficas

### ⚠️ Problemas Comunes

| Síntoma Visual | Problema | Solución |
|----------------|----------|----------|
| Panel 3 con "bandas" | Posterización (pérdida de gradientes) | Usar parámetros más suaves |
| Panel 5 con ruido granular | Amplificación de ruido | Aplicar filtro de suavizado previo |
| Histograma con vacíos | Pérdida de tonalidades | Reducir intensidad de transformación |
| SSIM < 0.5 (no negativo) | Sobre-procesamiento | Ajustar parámetros |
| Δσ negativo | Pérdida de contraste | Cambiar técnica |

---

## 💡 Tips para Análisis Visual Rápido

### Checklist de 30 Segundos

1. ✅ **Panel 3:** ¿Se ve mejor que Panel 2?
2. ✅ **Panel 4:** ¿El histograma se distribuyó mejor?
3. ✅ **SSIM > 0.75:** ¿Estructura preservada?
4. ✅ **Δσ > 0:** ¿Contraste mejorado?
5. ✅ **Panel 5:** ¿Cambios uniformes sin ruido?

Si **todas** son ✅ → Procesamiento exitoso

---

## 📁 Dónde Encontrar las Gráficas

### Estructura de Directorios

```
nombre_tecnica/
├── imagen_1/
│   ├── imagen_procesada.png         ← Resultado final
│   ├── metricas_*.txt                ← Números detallados
│   └── visualizacion_*.png           ← GRÁFICA COMPLETA (6 paneles)
├── imagen_2/
│   └── ...
└── imagen_3/
    └── ...
```

### Nombres de Archivos de Gráficas

| Técnica | Archivo de Visualización |
|---------|--------------------------|
| Gamma | `visualizacion_normalizada.png` |
| Log | `visualizacion_normalizada.png` |
| Ecualización | `visualizacion_ecualizacion.png` |
| Estiramiento Lineal | `visualizacion_estiramiento.png` |
| Estiramiento No Lineal | `visualizacion_estiramiento_no_lineal.png` |
| Negativo | `visualizacion_negativo.png` |

---

## 🎓 Comparador Visual (NUEVO)

### Script: `visualizador_resultados.py`

**Funcionalidad:**
Genera una **mega-comparación** lado a lado de TODAS las técnicas aplicadas a una imagen.

**Salida:**
```
comparaciones_tecnicas/
└── comparacion_imagen_X.png
    ├── Imagen Original (panel grande)
    ├── Gamma (con métricas)
    ├── Log (con métricas)
    ├── Ecualización (con métricas)
    ├── Lineal (con métricas)
    ├── No Lineal (con métricas)
    └── Negativo (con métricas)
```

**Incluye:**
- Ranking por SSIM (1º 🥇, 2º 🥈, 3º 🥉)
- Ranking por SNR
- Visualización unificada

**Cuándo usar:**
Después de ejecutar **Procesamiento Completo** (opción 7 del menú) para decidir cuál técnica funcionó mejor.

---

## 🔗 Recursos Adicionales

- **Guía de Usuario:** `GUIA_RAPIDA.md`
- **Documentación Técnica:** `README_TECNICO.md`
- **Código Fuente:** `image_utils.py`

---

*Guía actualizada: Diciembre 2025*  
*Para consultas técnicas detalladas, ver `README_TECNICO.md`*
