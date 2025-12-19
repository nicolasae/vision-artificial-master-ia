# 📄 Insumos para Paper Académico - Tema 6

## 📋 Descripción General

Esta carpeta contiene **todos los materiales necesarios** para el paper académico sobre técnicas de procesamiento de imágenes del Tema 6. Los archivos están organizados y listos para incluir directamente en Overleaf.

**Fecha de generación:** 2025-12-18  
**Imágenes procesadas:** 4 (3219.png, 5013.png, 2157.png, 3706.png)  
**Técnicas aplicadas:** 6  
**Total de procesamientos:** 24

---

## 📁 Estructura de Carpetas

```
PAPER_INSUMOS/
├── 01_originales/              ← Imágenes originales (4 archivos)
├── 02_imagenes_procesadas/     ← Resultados de cada técnica (24 archivos)
│   ├── 3219/
│   ├── 5013/
│   ├── 2157/
│   └── 3706/
├── 03_mosaicos_comparativos/   ← Figuras listas para el paper (4 archivos)
├── 04_histogramas/             ← Histogramas individuales (28 archivos)
│   ├── 3219/
│   ├── 5013/
│   ├── 2157/
│   └── 3706/
└── 05_tablas_datos/            ← Datos y código LaTeX (3 archivos)
    ├── resumen_resultados.csv
    ├── run_metadata.json
    └── figuras_paper.tex
```

---

## 🖼️ Contenido Detallado

### 1️⃣ Originales (01_originales/)
- **4 imágenes PNG** en resolución original (1080×720 RGB)
- Copias exactas de las imágenes fuente
- **Uso:** Referencia y comparación visual

### 2️⃣ Imágenes Procesadas (02_imagenes_procesadas/)
- **24 imágenes PNG** (4 imágenes × 6 técnicas)
- Resolución original preservada
- Nomenclatura: `{id}_{tecnica}.png`
- **Técnicas incluidas:**
  1. Estiramiento Lineal
  2. Estiramiento No Lineal (sigmoide k=10, x₀=0.5)
  3. Corrección Gamma (γ=0.3)
  4. Transformación Logarítmica (c=1.0)
  5. Negativo
  6. Ecualización del Histograma

### 3️⃣ Mosaicos Comparativos (03_mosaicos_comparativos/)
- **4 figuras PNG de alta resolución (300 DPI)**
- Layout: Grid 2×4 (Original + 6 técnicas + Info)
- Incluye valores SSIM para cada técnica
- **LISTO PARA INCLUIR EN EL PAPER**
- Tamaño: ~3-5 MB cada uno (óptimo para publicación)

**Ejemplo de uso en LaTeX:**
```latex
\includegraphics[width=\textwidth]{mosaico_comparativo_3219.png}
```

### 4️⃣ Histogramas (04_histogramas/)
- **28 gráficas PNG (300 DPI)**
  - 4 histogramas de originales
  - 24 histogramas de resultados
- Histogramas RGB con canales separados
- Nomenclatura: `histograma_{id}_{tecnica}.png`
- **Uso:** Análisis cuantitativo y figuras complementarias

### 5️⃣ Tablas y Datos (05_tablas_datos/)

#### `resumen_resultados.csv`
Tabla con **24 filas** (una por imagen-técnica) conteniendo:
- `imagen`: Nombre del archivo original
- `tecnica`: Nombre de la técnica aplicada
- `parametros`: Parámetros en formato JSON
- `ruta_salida`: Path relativo de la imagen procesada
- `ruta_histograma`: Path relativo del histograma

**Ejemplo de fila:**
```csv
3219.png,Estiramiento Lineal,"{""min_out"": 0, ""max_out"": 255}",PAPER_INSUMOS\02_imagenes_procesadas\3219\3219_estiramiento_lineal.png,PAPER_INSUMOS\04_histogramas\3219\histograma_3219_estiramiento_lineal.png
```

#### `run_metadata.json`
Metadatos completos de la ejecución:
```json
{
  "fecha_ejecucion": "2025-12-18T22:05:52",
  "imagenes_procesadas": [...],
  "tecnicas_aplicadas": [...],
  "estructura_salida": {...},
  "estadisticas": {
    "total_imagenes": 4,
    "total_tecnicas": 6,
    "total_procesamientos": 24,
    "archivos_generados": {...}
  }
}
```

#### `figuras_paper.tex`
**Código LaTeX listo para copiar y pegar** en Overleaf:
- 4 bloques `\begin{figure}` con los mosaicos
- 1 tabla con resumen de técnicas y parámetros
- Labels predefinidos para referencias cruzadas

---

## 🚀 Cómo Usar en Overleaf

### Paso 1: Subir Archivos
```
1. Crear carpeta "figures/" en tu proyecto Overleaf
2. Subir TODO el contenido de PAPER_INSUMOS/
3. Mantener la estructura de subcarpetas
```

### Paso 2: Incluir Figuras
Abrir `05_tablas_datos/figuras_paper.tex` y copiar el código:

```latex
% En tu documento principal:

% Incluir mosaico individual
\begin{figure}[htbp]
  \centering
  \includegraphics[width=\textwidth]{PAPER_INSUMOS/03_mosaicos_comparativos/mosaico_comparativo_3219.png}
  \caption{Comparativa de técnicas de procesamiento aplicadas a la imagen 3219.}
  \label{fig:mosaico_3219}
\end{figure}

% Referenciar en el texto:
Como se observa en la Figura~\ref{fig:mosaico_3219}, el estiramiento lineal...
```

### Paso 3: Incluir Tabla de Técnicas
```latex
\begin{table}[htbp]
  \centering
  \caption{Técnicas de procesamiento aplicadas}
  \label{tab:tecnicas}
  \begin{tabular}{llp{6cm}}
    \hline
    \textbf{Técnica} & \textbf{Código} & \textbf{Parámetros} \\
    \hline
    Estiramiento Lineal & \texttt{estiramiento\_lineal} & min\_out=0, max\_out=255 \\
    Estiramiento No Lineal & \texttt{estiramiento\_no\_lineal} & k=10, x0=0.5 \\
    Corrección Gamma & \texttt{correccion\_gamma} & gamma=0.3 \\
    Transformación Logarítmica & \texttt{transformacion\_log} & c=1.0 \\
    Negativo & \texttt{negativo} & N/A \\
    Ecualización Histograma & \texttt{ecualizacion\_histograma} & N/A \\
    \hline
  \end{tabular}
\end{table}
```

### Paso 4: Incluir Histogramas Individuales
```latex
\begin{figure}[htbp]
  \centering
  \includegraphics[width=0.45\textwidth]{PAPER_INSUMOS/04_histogramas/3219/histograma_original_3219.png}
  \includegraphics[width=0.45\textwidth]{PAPER_INSUMOS/04_histogramas/3219/histograma_3219_estiramiento_lineal.png}
  \caption{Histogramas: (izq) original, (der) estiramiento lineal.}
  \label{fig:hist_3219}
\end{figure}
```

---

## 📊 Métricas Incluidas

Cada mosaico comparativo muestra el **SSIM (Structural Similarity Index)** entre la imagen original y cada resultado:

| SSIM | Interpretación |
|------|----------------|
| > 0.95 | Casi idéntica |
| 0.80 - 0.95 | Muy similar |
| 0.50 - 0.80 | Similar |
| < 0.50 | Significativamente diferente |

---

## 🔧 Parámetros de las Técnicas

### Estiramiento Lineal
```
min_out = 0
max_out = 255
Normalización al rango completo [0, 255]
```

### Estiramiento No Lineal
```
k = 10        (pendiente de la sigmoide)
x₀ = 0.5      (punto de inflexión)
Función: σ(x) = 1/(1 + e^(-k(x-x₀)))
```

### Corrección Gamma
```
γ = 0.3
s = r^γ
Aumenta brillo en imágenes oscuras
```

### Transformación Logarítmica
```
c = 1.0
s = c·log(1 + r)
Compresión de rango dinámico
```

### Negativo
```
s = 255 - r
Inversión de intensidades
```

### Ecualización del Histograma
```
Redistribución mediante CDF
Mejora contraste global
```

---

## 📈 Análisis de Resultados

### Para el Paper - Secciones Sugeridas:

#### 1. Metodología
```
"Se procesaron 4 imágenes de rostros en condiciones de baja iluminación 
(720×1080 píxeles, RGB) aplicando 6 técnicas de mejora de contraste del 
Tema 6. Los parámetros utilizados se detallan en la Tabla~\ref{tab:tecnicas}."
```

#### 2. Resultados
```
"La Figura~\ref{fig:mosaico_3219} muestra la comparativa visual de todas 
las técnicas aplicadas a la imagen 3219. Los valores SSIM indican que..."
```

#### 3. Discusión
- **Estiramiento lineal:** SSIM ≈ 1.0 (preserva estructura perfectamente)
- **Gamma γ=0.3:** Mejora considerable en zonas oscuras
- **Ecualización:** Mayor contraste pero puede sobre-saturar
- **Negativo:** Inversión completa (útil para análisis de sombras)

---

## 🗂️ Trazabilidad

Toda la información de trazabilidad está en `run_metadata.json`:
- Fecha y hora exacta de procesamiento
- Lista completa de imágenes procesadas
- Parámetros por técnica
- Estructura de carpetas de salida
- Estadísticas de archivos generados

---

## ✅ Checklist para el Paper

- [ ] Subir carpeta PAPER_INSUMOS/ completa a Overleaf
- [ ] Incluir al menos 2 mosaicos comparativos (Fig. 1 y 2)
- [ ] Agregar tabla de técnicas y parámetros
- [ ] Incluir 2-4 histogramas representativos
- [ ] Referenciar archivos CSV y JSON en metodología
- [ ] Citar valores SSIM en análisis de resultados
- [ ] Mencionar resolución y características de las imágenes
- [ ] Describir parámetros específicos usados

---

## 🔄 Regeneración

Para regenerar los insumos (con nuevos parámetros o imágenes):

```bash
# Editar parámetros en scripts/generar_insumos_paper.py
# Luego ejecutar:
python scripts/generar_insumos_paper.py
```

Esto reemplazará todo el contenido de PAPER_INSUMOS/ preservando la estructura.

---

## 📞 Soporte

**Archivos clave para referencia:**
- `resumen_resultados.csv` - Tabla completa de resultados
- `run_metadata.json` - Metadatos de ejecución
- `figuras_paper.tex` - Código LaTeX listo para usar

**Troubleshooting:**
- Si las rutas no funcionan en Overleaf, usa rutas relativas desde la raíz del proyecto
- Reemplazar `\` por `/` en Windows si es necesario
- Verificar que los archivos PNG se suban correctamente (no se corrompan)

---

**Generado por:** Sistema de Procesamiento de Imágenes v2.0  
**Proyecto:** Master IA - Visión Artificial  
**Fecha:** 18 de Diciembre de 2025
