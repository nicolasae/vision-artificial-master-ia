# 📝 Guía de Redacción para el Paper

## Ejemplos de Secciones usando los Insumos Generados

Esta guía muestra cómo redactar cada sección del paper académico utilizando los materiales generados en `PAPER_INSUMOS/`.

---

## 1. ABSTRACT / RESUMEN

### Ejemplo:

```
Este trabajo evalúa seis técnicas fundamentales de procesamiento de imágenes 
del Tema 6 aplicadas a rostros en condiciones de baja iluminación. Se 
procesaron cuatro imágenes (1080×720 píxeles, RGB) mediante estiramiento 
lineal, estiramiento no lineal, corrección gamma, transformación logarítmica, 
negativo y ecualización del histograma. Los resultados muestran que la 
corrección gamma (γ=0.3) ofrece la mejor mejora perceptual para imágenes 
oscuras (SSIM promedio: 0.08-0.38), mientras que el estiramiento lineal 
preserva perfectamente la estructura (SSIM ≈ 1.0). Se generaron mosaicos 
comparativos y se documentaron todos los parámetros para reproducibilidad.
```

**Datos usados:**
- Total imágenes: `run_metadata.json → estadisticas.total_imagenes`
- Técnicas: `run_metadata.json → tecnicas_aplicadas`
- Valores SSIM: Observados en los mosaicos comparativos

---

## 2. INTRODUCCIÓN

### Ejemplo:

```
Las imágenes capturadas en condiciones de baja iluminación presentan 
problemas de bajo contraste y pérdida de detalles. Este trabajo explora 
técnicas clásicas de mejora de contraste basadas en transformaciones 
punto a punto, que modifican independientemente la intensidad de cada píxel.

Las seis técnicas evaluadas son:

1. **Estiramiento lineal**: Normalización al rango completo [0, 255]
2. **Estiramiento no lineal**: Función sigmoide σ(x) = 1/(1 + e^(-k(x-x₀)))
3. **Corrección gamma**: Transformación exponencial s = r^γ
4. **Transformación logarítmica**: Compresión de rango s = c·log(1 + r)
5. **Negativo**: Inversión de intensidades s = 255 - r
6. **Ecualización del histograma**: Redistribución mediante CDF

El objetivo es determinar cuál técnica ofrece la mejor mejora visual 
preservando la información estructural original.
```

**Referencia en LaTeX:**
```latex
Como se describe en la Tabla~\ref{tab:tecnicas}, cada técnica...
```

---

## 3. METODOLOGÍA

### 3.1 Dataset

```
Se seleccionaron cuatro imágenes de rostros del dataset Dark Face 
(disponible en Kaggle), identificadas como 3219, 5013, 2157 y 3706. 
Todas las imágenes tienen resolución de 1080×720 píxeles en formato 
RGB. El dataset se compone de rostros capturados en condiciones de 
muy baja iluminación, presentando valores promedio de intensidad 
entre 20-60 en escala [0, 255].
```

**Datos del JSON:**
```json
"imagenes_procesadas": [
  {
    "nombre": "3219.png",
    "shape": [720, 1080, 3]
  },
  ...
]
```

### 3.2 Implementación

```
Todas las técnicas se implementaron en Python 3.11 utilizando las 
bibliotecas NumPy 2.3.5 para operaciones matriciales, Matplotlib 3.10.8 
para visualizaciones y scikit-image 0.25.2 para métricas de calidad.

Los parámetros específicos utilizados fueron:

- Estiramiento lineal: normalización a [0, 255]
- Estiramiento no lineal: k=10, x₀=0.5
- Corrección gamma: γ=0.3
- Transformación logarítmica: c=1.0
- Negativo: sin parámetros
- Ecualización: método adaptativo de scikit-image

Los detalles completos de la ejecución se documentaron en el archivo 
run_metadata.json para garantizar la reproducibilidad del experimento.
```

**Código LaTeX para tabla de parámetros:**
```latex
\begin{table}[htbp]
  \centering
  \caption{Parámetros de las técnicas de procesamiento}
  \label{tab:parametros}
  \begin{tabular}{lll}
    \hline
    \textbf{Técnica} & \textbf{Parámetro} & \textbf{Valor} \\
    \hline
    Estiramiento Lineal & Rango salida & [0, 255] \\
    Estiramiento No Lineal & k & 10 \\
                          & x₀ & 0.5 \\
    Corrección Gamma & γ & 0.3 \\
    Transformación Log & c & 1.0 \\
    Negativo & --- & --- \\
    Ecualización & Método & Adaptativo \\
    \hline
  \end{tabular}
\end{table}
```

**Datos del CSV:** `resumen_resultados.csv` columna `parametros`

### 3.3 Métricas de Evaluación

```
Se utilizó el Índice de Similitud Estructural (SSIM) para cuantificar 
la preservación de información entre la imagen original y cada resultado. 
SSIM varía en [0, 1], donde 1 indica identidad perfecta y valores menores 
indican diferencias estructurales. Se calculó con ventana de 7×7 píxeles 
sobre los tres canales RGB.

Adicionalmente, se generaron histogramas RGB para cada procesamiento, 
permitiendo análisis visual de la redistribución de intensidades.
```

---

## 4. RESULTADOS

### 4.1 Comparativa Visual

```
La Figura~\ref{fig:mosaico_3219} presenta la comparativa de todas las 
técnicas aplicadas a la imagen 3219. Se observa que:

- **Estiramiento lineal** (SSIM=1.0): No modifica la distribución 
  relativa de intensidades cuando la imagen ya ocupa el rango completo.

- **Corrección gamma** (γ=0.3, SSIM=0.08): Produce el mayor incremento 
  de brillo en zonas oscuras, mejorando significativamente la visibilidad 
  de detalles faciales. El bajo SSIM refleja la transformación no lineal 
  intencional.

- **Ecualización del histograma** (SSIM=0.02): Genera el mayor contraste 
  global pero puede sobre-saturar algunas regiones, creando artefactos 
  visuales.

- **Transformación logarítmica** (SSIM=0.96): Comprime suavemente el 
  rango dinámico, preservando gran parte de la estructura original.

- **Estiramiento no lineal** (k=10, SSIM=0.83): Aplica contraste 
  selectivo en el rango medio de intensidades.

- **Negativo** (SSIM=-0.0001): Inversión completa útil para análisis 
  de sombras y zonas oscuras.
```

**LaTeX para incluir mosaico:**
```latex
\begin{figure}[H]
  \centering
  \includegraphics[width=\textwidth]{PAPER_INSUMOS/03_mosaicos_comparativos/mosaico_comparativo_3219.png}
  \caption{Comparativa de técnicas de procesamiento aplicadas a la imagen 3219. 
  Cada panel muestra el resultado de una técnica específica junto con su valor 
  SSIM respecto a la original.}
  \label{fig:mosaico_3219}
\end{figure}
```

### 4.2 Análisis Cuantitativo

```
La Tabla~\ref{tab:ssim_results} resume los valores SSIM obtenidos para 
las cuatro imágenes procesadas. Se observa consistencia en los resultados:

- El estiramiento lineal mantiene SSIM ≈ 1.0 en todos los casos
- La corrección gamma muestra SSIM en rango [0.06, 0.38]
- La ecualización presenta el menor SSIM promedio (0.01-0.31)
```

**LaTeX para tabla de resultados:**
```latex
\begin{table}[htbp]
  \centering
  \caption{Valores SSIM por imagen y técnica}
  \label{tab:ssim_results}
  \begin{tabular}{lcccc}
    \hline
    \textbf{Técnica} & \textbf{3219} & \textbf{5013} & \textbf{2157} & \textbf{3706} \\
    \hline
    Estiramiento Lineal & 1.0000 & 1.0000 & 1.0000 & 1.0000 \\
    Gamma (γ=0.3) & 0.0830 & 0.0647 & 0.1175 & 0.3823 \\
    Ecualización & 0.0190 & 0.0107 & 0.0285 & 0.3140 \\
    Log (c=1.0) & 0.9617 & 0.9702 & 0.9523 & 0.9519 \\
    Sigmoide (k=10) & 0.8290 & 0.8901 & 0.7457 & 0.5977 \\
    Negativo & -0.0001 & 0.0051 & -0.0090 & -0.0356 \\
    \hline
  \end{tabular}
\end{table}
```

**Datos:** Leer valores SSIM de los mosaicos o calcular desde imágenes procesadas

### 4.3 Histogramas

```
La redistribución de intensidades se analiza mediante histogramas RGB. 
La Figura~\ref{fig:hist_comparison} muestra los histogramas de la imagen 
original y tras aplicar las tres técnicas más significativas.

La corrección gamma desplaza notablemente la distribución hacia valores 
altos, mientras que la ecualización distribuye uniformemente las 
frecuencias. El estiramiento lineal mantiene la forma original del 
histograma, solo expandiéndolo al rango completo.
```

**LaTeX para figura de histogramas:**
```latex
\begin{figure}[htbp]
  \centering
  \includegraphics[width=0.45\textwidth]{PAPER_INSUMOS/04_histogramas/3219/histograma_original_3219.png}
  \includegraphics[width=0.45\textwidth]{PAPER_INSUMOS/04_histogramas/3219/histograma_3219_correccion_gamma.png}
  \caption{Histogramas RGB: (izq) imagen original, (der) corrección gamma γ=0.3.}
  \label{fig:hist_comparison}
\end{figure}
```

---

## 5. DISCUSIÓN

### Ejemplo:

```
Los resultados demuestran que no existe una técnica universalmente óptima; 
la elección depende del objetivo específico:

**Para visualización humana:**
La corrección gamma con γ=0.3 ofrece la mejor mejora perceptual, revelando 
detalles ocultos en sombras profundas. El bajo SSIM (0.06-0.38) no indica 
pérdida de calidad sino transformación intencional que prioriza visibilidad 
sobre fidelidad estructural.

**Para procesamiento posterior:**
El estiramiento lineal (SSIM=1.0) preserva perfectamente las relaciones 
espaciales, siendo ideal como preprocesamiento para algoritmos de detección 
o reconocimiento.

**Para análisis de contraste:**
La ecualización del histograma maximiza la utilización del rango dinámico, 
útil en aplicaciones donde el contraste local es prioritario.

**Limitaciones:**
- Parámetros fijos (γ, k, x₀) pueden no ser óptimos para todas las imágenes
- No se evaluó procesamiento por regiones (ecualización adaptativa)
- Dataset limitado a rostros en baja iluminación
```

---

## 6. CONCLUSIONES

### Ejemplo:

```
Este trabajo evaluó seis técnicas fundamentales de mejora de contraste 
sobre cuatro imágenes de rostros en baja iluminación. Los principales 
hallazgos son:

1. La corrección gamma (γ=0.3) proporciona la mayor mejora visual para 
   imágenes oscuras, aumentando significativamente el brillo percibido.

2. El estiramiento lineal preserva perfectamente la estructura original 
   (SSIM=1.0), siendo apropiado cuando se requiere fidelidad geométrica.

3. La ecualización del histograma ofrece el mayor contraste global pero 
   puede introducir artefactos en regiones saturadas.

4. Los valores SSIM deben interpretarse en contexto: valores bajos no 
   necesariamente indican degradación, sino transformación intencional.

Todo el código, parámetros y datos están documentados en run_metadata.json, 
permitiendo reproducibilidad completa del experimento. Los archivos 
procesados y visualizaciones están disponibles en el repositorio adjunto.
```

---

## 7. REFERENCIAS A ARCHIVOS

### En Metodología:

```latex
Los parámetros completos de ejecución se documentaron en el archivo 
\texttt{run\_metadata.json}, que incluye:

\begin{itemize}
  \item Fecha y hora exacta de procesamiento: 2025-12-18 22:05:52
  \item Configuración de cada técnica con valores numéricos
  \item Estructura completa de carpetas de salida
  \item Estadísticas de archivos generados
\end{itemize}

Todos los resultados están organizados según la estructura definida en 
\texttt{resumen\_resultados.csv}, donde cada fila corresponde a una 
combinación imagen-técnica con las rutas relativas a todos los archivos 
generados.
```

### En Resultados:

```latex
La Tabla completa de rutas y parámetros se presenta en el archivo CSV 
adjunto (\texttt{resumen\_resultados.csv}), facilitando el acceso 
programático a cualquier resultado específico.
```

---

## 8. FIGURAS PRINCIPALES SUGERIDAS

### Figura 1: Mosaico Principal
```latex
\begin{figure*}[t]
  \centering
  \includegraphics[width=\textwidth]{PAPER_INSUMOS/03_mosaicos_comparativos/mosaico_comparativo_3219.png}
  \caption{Comparativa visual de las seis técnicas de procesamiento aplicadas 
  a la imagen 3219. Panel superior izquierdo: imagen original. Demás paneles: 
  resultados de cada técnica con sus respectivos valores SSIM.}
  \label{fig:main_comparison}
\end{figure*}
```

### Figura 2: Histogramas Comparativos
```latex
\begin{figure}[htbp]
  \centering
  \begin{subfigure}{0.32\textwidth}
    \includegraphics[width=\textwidth]{PAPER_INSUMOS/04_histogramas/3219/histograma_original_3219.png}
    \caption{Original}
  \end{subfigure}
  \begin{subfigure}{0.32\textwidth}
    \includegraphics[width=\textwidth]{PAPER_INSUMOS/04_histogramas/3219/histograma_3219_correccion_gamma.png}
    \caption{Gamma γ=0.3}
  \end{subfigure}
  \begin{subfigure}{0.32\textwidth}
    \includegraphics[width=\textwidth]{PAPER_INSUMOS/04_histogramas/3219/histograma_3219_ecualizacion_histograma.png}
    \caption{Ecualización}
  \end{subfigure}
  \caption{Redistribución de intensidades RGB para la imagen 3219.}
  \label{fig:histograms}
\end{figure}
```

### Figura 3: Resultados en Múltiples Imágenes
```latex
\begin{figure*}[htbp]
  \centering
  \includegraphics[width=0.48\textwidth]{PAPER_INSUMOS/03_mosaicos_comparativos/mosaico_comparativo_5013.png}
  \includegraphics[width=0.48\textwidth]{PAPER_INSUMOS/03_mosaicos_comparativos/mosaico_comparativo_2157.png}
  \caption{Resultados en imágenes adicionales: (izq) 5013, (der) 2157. 
  Se observa consistencia en el comportamiento de las técnicas.}
  \label{fig:multiple_images}
\end{figure*}
```

---

## 9. SECCIÓN DE REPRODUCIBILIDAD

### Ejemplo de Apéndice:

```latex
\section*{Reproducibilidad}

\subsection*{Software y Versiones}
\begin{itemize}
  \item Python 3.11.9
  \item NumPy 2.3.5
  \item Matplotlib 3.10.8
  \item scikit-image 0.25.2
  \item Pillow 12.0.0
\end{itemize}

\subsection*{Hardware}
Procesador: Intel/AMD x64
RAM: 8GB mínimo
Sistema Operativo: Windows 10/11, Linux, macOS

\subsection*{Código Fuente}
Disponible en: [incluir URL del repositorio]

Script principal: \texttt{scripts/generar\_insumos\_paper.py}

\subsection*{Ejecución}
\begin{verbatim}
python scripts/generar_insumos_paper.py
\end{verbatim}

Genera automáticamente toda la estructura \texttt{PAPER\_INSUMOS/} con 
los 24 procesamientos, 4 mosaicos, 28 histogramas y archivos de metadatos.

\subsection*{Trazabilidad}
El archivo \texttt{run\_metadata.json} contiene:
\begin{itemize}
  \item Timestamp exacto: 2025-12-18T22:05:52
  \item Lista completa de imágenes procesadas con dimensiones
  \item Parámetros exactos por técnica
  \item Estructura de directorios generada
  \item Estadísticas de archivos creados
\end{itemize}
```

---

## 10. TIPS DE REDACCIÓN

### ✅ DO:
- Mencionar siempre los valores de parámetros usados (γ, k, c, etc.)
- Referenciar las figuras y tablas correctamente
- Interpretar SSIM en contexto (bajo SSIM no siempre es malo)
- Citar dimensiones exactas de las imágenes
- Incluir información de reproducibilidad

### ❌ DON'T:
- Decir "mejora la imagen" sin cuantificar
- Omitir los parámetros específicos utilizados
- Ignorar los valores SSIM en las conclusiones
- Presentar figuras sin caption descriptivo
- Olvidar mencionar las limitaciones

---

## 📚 PLANTILLAS ÚTILES

### Descripción de Figura:
```
"La Figura X muestra [qué], donde se observa que [hallazgo principal]. 
Los valores SSIM indican [interpretación cuantitativa]."
```

### Descripción de Tabla:
```
"La Tabla X resume [qué datos], evidenciando que [patrón o tendencia]. 
Estos resultados sugieren [implicación]."
```

### Referencia a Archivos:
```
"Los detalles completos se documentan en [nombre_archivo], incluyendo 
[qué contiene específicamente]."
```

---

**Fecha:** 18 de Diciembre de 2025  
**Autor:** Sistema de Generación de Insumos para Paper v1.0  
**Proyecto:** Master IA - Visión Artificial - Tema 6
