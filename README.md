# 🖼️ Sistema de Procesamiento de Imágenes

## Sistema Completo con Visualizaciones Gráficas Automáticas

[![Python 3.11](https://img.shields.io/badge/python-3.11-blue.svg)](https://www.python.org/downloads/)
[![NumPy](https://img.shields.io/badge/numpy-2.3.5-orange.svg)](https://numpy.org/)
[![Matplotlib](https://img.shields.io/badge/matplotlib-3.10.8-green.svg)](https://matplotlib.org/)

---

## ✨ Características Principales

### 📊 **TODAS las funciones generan gráficas automáticamente**

Cada técnica produce **3 archivos por imagen**:

1. 🖼️ **Imagen procesada** - Resultado visual en alta calidad
2. 📄 **Métricas detalladas** - Archivo TXT con todos los valores numéricos
3. 📊 **Visualización completa** - Gráfica de 4-6 paneles con:
   - Curva de transformación matemática
   - Imagen original vs procesada
   - Histogramas comparativos
   - Tabla de métricas (SSIM, SNR, entropía, etc.)

---

## 🎯 Inicio Rápido

### 1. Instalación

```bash
# Instalar dependencias
pip install -r requirements.txt
```

### 2. 📄 Generación de Insumos para Paper (NUEVO)

```bash
python scripts/generar_insumos_paper.py
```

**Genera automáticamente TODO lo necesario para el paper:**
- ✅ 24 imágenes procesadas (4 imágenes × 6 técnicas)
- ✅ 4 mosaicos comparativos listos para Overleaf
- ✅ 28 histogramas individuales (PNG 300 DPI)
- ✅ Tabla CSV con todos los resultados
- ✅ Archivo JSON con metadatos de trazabilidad
- ✅ Código LaTeX listo para copiar/pegar

**Salida organizada en:** `PAPER_INSUMOS/`
- `01_originales/` - Imágenes originales
- `02_imagenes_procesadas/` - Resultados por técnica
- `03_mosaicos_comparativos/` - Figuras para el paper
- `04_histogramas/` - Gráficas individuales
- `05_tablas_datos/` - CSV, JSON y código LaTeX

### 3. Procesamiento Completo Automático

```bash
python scripts/ejecutar_procesamiento_completo.py
```

**Ejecuta automáticamente:**
- ✅ Limpia resultados anteriores (reinicio limpio)
- ✅ Procesa 4 imágenes con 6 técnicas = 24 procesamientos
- ✅ Genera todas las gráficas e histogramas
- ✅ Crea carpeta `RESULTADOS_FINALES/` consolidada
- ✅ Genera galerías con las 4 imágenes juntas por técnica
- ✅ Crea índice HTML interactivo para visualizar todo
- ✅ Produce resumen completo con estadísticas

### 3. Usar el Menú Interactivo

```bash
python menu_procesamiento.py
```

**El menú te permite:**
- ✅ Ver todas las técnicas disponibles con descripción
- ✅ Ejecutar cualquier técnica individualmente
- ✅ Ver qué gráficas genera cada función
- ✅ Abrir carpetas de resultados
- ✅ Comparar todas las técnicas visualmente

---

## 📋 Técnicas Disponibles

| # | Técnica | Gráficas Generadas | Casos de Uso |
|---|---------|-------------------|--------------|
| 1 | **Corrección Gamma** | 4 paneles: curva γ, imágenes, histogramas, métricas | Imágenes muy oscuras/claras |
| 2 | **Transformación Log** | 6 paneles: curva log, imágenes, histogramas, diferencias | HDR, espectros, astronomía |
| 3 | **Ecualización Histograma** | 6 paneles: CDF, imágenes, histogramas comparativos | Bajo contraste global |
| 4 | **Estiramiento Lineal** | 6 paneles: función lineal, 3 imágenes, histogramas | Normalización, rango reducido |
| 5 | **Estiramiento No Lineal** | 6 paneles: sigmoide, imágenes, histogramas, tabla | Contraste selectivo |
| 6 | **Transformación Negativa** | 6 paneles: inversión, imágenes, histogramas, diferencias | Mamografías, rayos X |
| 7 | **Procesamiento Completo** | Todas las anteriores | Comparar todas las técnicas |

---

## 📊 Ejemplo de Visualización Generada

### Cada técnica genera automáticamente esta estructura:

```
┌─────────────────────┬─────────────────────┬─────────────────────┐
│  CURVA MATEMÁTICA   │  IMAGEN ORIGINAL    │  IMAGEN PROCESADA   │
│  (Transformación)   │  (Entrada)          │  (Resultado)        │
├─────────────────────┼─────────────────────┼─────────────────────┤
│  HISTOGRAMAS        │  DIFERENCIA         │  TABLA MÉTRICAS     │
│  (Original vs Proc) │  (Cambios visuales) │  (SSIM, SNR, etc.)  │
└─────────────────────┴─────────────────────┴─────────────────────┘
```

**Ejemplo real de estiramiento de contraste:**

![Visualización](attachments/ejemplo_visualizacion.png)

- **Panel Superior Izq:** Función matemática s = (r - r_min)/(r_max - r_min)
- **Panel Superior Centro:** Imagen original (comprimida)
- **Panel Superior Der:** Imagen estirada (rango completo)
- **Panel Inferior Izq:** Histogramas overlayed (azul = original, rojo = procesada)
- **Panel Inferior Centro:** Mapa de calor de diferencias
- **Panel Inferior Der:** Tabla de métricas numéricas

---

## 📁 Estructura de Salida

### Carpetas Individuales por Técnica

```
correcciones_gamma/
├── imagen_1_5172/
│   ├── imagen_gamma_0.3_normalizada.png
│   ├── metricas_normalizada.txt
│   └── (sin visualización - usa índice HTML)
└── imagen_2_4530/
    └── ...

estiramiento_lineal/
├── imagen_1_5172/
│   ├── imagen_estirada.png
│   ├── metricas_estiramiento.txt
│   └── visualizacion_estiramiento.png  ← 📊 6 paneles
└── ...
```

### 🆕 Carpeta RESULTADOS_FINALES/ (Consolidada)

```
RESULTADOS_FINALES/
├── indice.html                        ← 🌐 ABRE ESTO EN TU NAVEGADOR
├── correcciones_gamma/
│   ├── galeria_4_imagenes_correcciones_gamma.png  ← 🖼️ 4 imágenes juntas
│   ├── imagen_1_5172/
│   ├── imagen_2_4530/
│   ├── imagen_3_1602/
│   └── imagen_4_4877/
├── transformaciones_logaritmicas/
│   ├── galeria_4_imagenes_transformaciones_logaritmicas.png
│   └── ...
├── ecualizacion_histograma/
│   ├── galeria_4_imagenes_ecualizacion_histograma.png
│   └── ...
├── estiramiento_lineal/
│   ├── galeria_4_imagenes_estiramiento_lineal.png
│   └── ...
├── estiramiento_no_lineal/
│   ├── galeria_4_imagenes_estiramiento_no_lineal.png
│   └── ...
└── transformaciones_negativas/
    ├── galeria_4_imagenes_transformaciones_negativas.png
    └── ...
```

**El archivo `indice.html` te muestra:**
- ✅ Todas las galerías de 4 imágenes por técnica
- ✅ Descripción de cada técnica
- ✅ Estadísticas generales del procesamiento
- ✅ Tiempos de ejecución
- ✅ Diseño visual moderno con gradientes

---

## 🎨 Comparador Visual (Opcional)

### Script adicional para comparar técnicas individuales

```bash
python utilidades/visualizador_resultados.py
```

**Resultado:**
- Una mega-imagen con todas las técnicas aplicadas a UNA imagen
- Ranking por SSIM (Similaridad Estructural)
- Ranking por SNR (Relación Señal-Ruido)
- Fácil selección de la mejor técnica visualmente

---

## 📊 Métricas Incluidas en las Gráficas

Todas las visualizaciones incluyen:

| Métrica | Descripción | Rango Óptimo |
|---------|-------------|--------------|
| **SSIM** | Similaridad estructural | 0.80 - 0.95 |
| **SNR** | Relación señal-ruido | > 10 dB |
| **PSNR** | Peak SNR | > 30 dB |
| **Entropía** | Complejidad de información | 4 - 7 bits |
| **Desv. Std** | Medida de contraste | Mayor = más contraste |
| **Rango** | [min, max] intensidades | [0, 1] ideal |

---

## 🚀 Uso Paso a Paso

### Opción 1: Menú Interactivo (Más Fácil)

```bash
python menu_procesamiento.py
```

1. El menú muestra las imágenes disponibles
2. Selecciona una técnica (1-7)
3. Presiona `[V]` para ver ejemplo de gráficas
4. Ejecuta la técnica → Se generan gráficas automáticamente
5. Presiona `[9]` para abrir carpeta de resultados
6. Presiona `[C]` para comparar todas las técnicas

### Opción 2: Scripts Individuales

```bash
# Corrección gamma (genera gráfica de 4 paneles)
python scripts/correccion_gamma.py

# Transformación logarítmica (genera gráfica de 6 paneles)
python scripts/transformacion_log.py

# Ecualización (genera gráfica de 6 paneles)
python scripts/ecualizacion_histograma.py

# etc...
```

### Opción 3: Procesamiento Completo

```bash
# Ejecuta TODAS las técnicas (genera todas las gráficas)
python scripts/ejecutar_procesamiento_completo.py

# Luego compara visualmente
python utilidades/visualizador_resultados.py
```

---

## 🔍 Interpretación Rápida de Gráficas

### ¿Cómo saber si el procesamiento fue exitoso?

**Checklist de 30 segundos:**

1. ✅ **Imagen procesada** (panel 3) se ve mejor que la original
2. ✅ **Histograma** (panel 4) se distribuyó mejor (menos picos concentrados)
3. ✅ **SSIM > 0.75** (panel 6) → Estructura preservada
4. ✅ **Δσ > 0** (panel 6) → Contraste mejorado
5. ✅ **Diferencia** (panel 5) es uniforme (sin ruido errático)

Si **TODAS** son ✅ → **Procesamiento exitoso** 🎉

---

## 📖 Documentación Completa

| Documento | Contenido |
|-----------|-----------|
| **documentacion/GUIA_RAPIDA.md** | Inicio rápido, casos de uso prácticos |
| **documentacion/GUIA_GRAFICAS.md** | 📊 **Explicación detallada de CADA gráfica generada** |
| **documentacion/README_TECNICO.md** | Documentación técnica exhaustiva, API |

---

## 💡 Ejemplos de Gráficas por Técnica

### 1. Corrección Gamma (γ = 0.3)

**Curva:** Exponencial cóncava  
**Efecto:** Aclara regiones oscuras  
**Histograma:** Desplazado a la derecha  
**SSIM típico:** 0.85 - 0.95

### 2. Transformación Logarítmica

**Curva:** Logarítmica (crece rápido al inicio)  
**Efecto:** Comprime altas luces, expande sombras  
**Histograma:** Pico en bajos valores expandido  
**Uso:** Imágenes HDR, astronomía

### 3. Ecualización de Histograma

**Curva:** CDF acumulada (escalera)  
**Efecto:** Distribuye intensidades uniformemente  
**Histograma:** Aplanado/uniforme  
**Δ Entropía:** +20% a +50%

### 4. Estiramiento Lineal

**Curva:** Línea recta diagonal  
**Efecto:** Normaliza al rango completo [0,1]  
**Histograma:** "Estirado" horizontalmente  
**Δσ:** +50% a +200%

### 5. Estiramiento No Lineal (Sigmoide)

**Curva:** Forma de S  
**Efecto:** Realza medios tonos selectivamente  
**Histograma:** Pico central expandido  
**Aplicación:** Contraste selectivo

### 6. Transformación Negativa

**Curva:** Línea diagonal inversa  
**Efecto:** Invierte intensidades (negativo fotográfico)  
**Histograma:** Invertido horizontalmente  
**SSIM:** 0.10 - 0.20 (esperado para inversión)

---

## 🎓 Casos de Uso por Disciplina

### 📷 Fotografía
- **Foto nocturna oscura** → Gamma (γ < 1) + visualización muestra curva de aclarado
- **Foto sobreexpuesta** → Gamma (γ > 1) + histograma muestra compresión

### 🏥 Medicina
- **Mamografía** → Negativo + gráfica muestra inversión perfecta
- **Rayos X** → Estiramiento Lineal + histograma expandido

### 🔭 Astronomía
- **Nebulosas débiles** → Log + curva logarítmica revela compresión HDR
- **Espectros** → Ecualización + histograma uniforme

### 🤖 Visión por Computadora
- **Preprocesamiento** → Ecualización + métricas verifican mejora
- **Normalización** → Lineal + gráfica confirma rango [0,1]

---

## 🛠️ Personalización de Gráficas

Todas las gráficas se generan con:
- **Resolución:** 150 DPI (alta calidad)
- **Formato:** PNG (sin pérdida)
- **Tamaño:** 16×10 pulgadas (típico)
- **Colorbars:** Incluidos para interpretación
- **Grids:** Activadas para lectura fácil

---

## ❓ FAQ - Gráficas

**P: ¿Puedo desactivar la generación de gráficas?**  
R: Sí, cambia `mostrar=False` en los scripts individuales.

**P: ¿Las gráficas se sobrescriben?**  
R: Sí, cada ejecución sobrescribe la carpeta de salida.

**P: ¿Puedo cambiar el DPI de las gráficas?**  
R: Sí, modifica el parámetro `dpi=150` en cada script.

**P: ¿Cómo veo las gráficas rápidamente?**  
R: Usa el menú → Opción `[9]` → Selecciona carpeta → Windows abre explorador automáticamente.

**P: ¿Qué gráfica debo revisar primero?**  
R: Siempre `visualizacion_*.png` → Panel 3 (imagen procesada) y Panel 6 (métricas).

---

## 🎯 Workflow Recomendado

```
1. Ejecutar menú
   └─> python menu_procesamiento.py

2. Presionar [V] para ver qué gráficas se generan
   
3. Seleccionar técnica (ej: [1] para Gamma)
   └─> Se generan automáticamente:
       • imagen_corregida_gamma.png
       • metricas_gamma.txt
       • visualizacion_normalizada.png ← GRÁFICA COMPLETA

4. Presionar [9] para abrir carpeta de resultados
   └─> Ver visualizacion_*.png

5. Interpretar gráfica:
   ✓ Panel 3 mejoró la imagen?
   ✓ SSIM > 0.75?
   ✓ Δσ > 0 (contraste mejorado)?

6. Si no satisface → Probar otra técnica

7. Cuando termines todas → Presionar [C] para comparar
   └─> Genera mega-gráfica con ranking
```

---

## 📞 Soporte

**Antes de preguntar:**
1. ✅ Revisa `GUIA_GRAFICAS.md` para interpretación detallada de gráficas
2. ✅ Revisa `GUIA_RAPIDA.md` para casos de uso
3. ✅ Ejecuta `[V]` en el menú para ver ejemplos

---

## 📦 Archivos del Sistema

```
📁 Sistema de Procesamiento
├── 🎮 menu_procesamiento.py          ← PUNTO DE ENTRADA (menú interactivo)
├── 📄 README.md                      ← Este archivo
├── 📋 requirements.txt               ← Dependencias
│
├── 📁 scripts/                       ← Técnicas de procesamiento
│   ├── correccion_gamma.py
│   ├── transformacion_log.py
│   ├── ecualizacion_histograma.py
│   ├── estiramiento_lineal.py
│   ├── estiramiento_no_lineal.py
│   ├── transformacion_negativa.py
│   └── ejecutar_procesamiento_completo.py
│
├── 📁 utilidades/                    ← Herramientas auxiliares
│   ├── image_utils.py               ← Funciones optimizadas
│   ├── visualizador_resultados.py   ← Comparador visual
│   └── analizar_imagenes.py         ← Descarga de dataset
│
├── 📁 documentacion/                 ← Guías y manuales
│   ├── GUIA_RAPIDA.md
│   ├── GUIA_GRAFICAS.md
│   └── README_TECNICO.md
│
└── 📁 imagenes_seleccionadas/        ← Imágenes de entrada
```

---

## 🎉 Resumen

### ✅ TODAS las funciones generan gráficas completas automáticamente

- 6 paneles informativos por imagen
- Métricas numéricas visualizadas
- Comparaciones histograma incluidas
- Curvas matemáticas mostradas
- Alta resolución (150 DPI)
- Formato PNG sin pérdida

### 🚀 Inicia ahora:

```bash
python menu_procesamiento.py
```

---

*Sistema actualizado: Diciembre 2025*  
*Todas las funciones incluyen generación automática de gráficas*  
*Para detalles de interpretación, ver `GUIA_GRAFICAS.md`*
