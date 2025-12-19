# Guía Rápida de Uso - Sistema de Procesamiento de Imágenes

## 📋 Inicio Rápido

### 1. Preparación

```bash
# Instalar dependencias
pip install -r requirements.txt

# Verificar instalación
python -c "import numpy, PIL, matplotlib, skimage; print('✓ Todo OK')"
```

### 2. Preparar Imágenes

- Colocar imágenes en la carpeta `imagenes_seleccionadas/`
- Formatos soportados: PNG, JPG, BMP
- Pueden ser color o escala de grises

### 3. Ejecutar Procesamiento

**Opción A: Procesamiento Completo (Recomendado)**
```bash
python ejecutar_procesamiento_completo.py
```

**Opción B: Técnicas Individuales**
```bash
python correccion_gamma.py
python transformacion_log.py
python ecualizacion_histograma.py
python estiramiento_lineal.py
python estiramiento_no_lineal.py
python transformacion_negativa.py
```

## 🎯 ¿Qué Técnica Usar?

### Decisión Rápida

| Tu imagen es... | Usa esta técnica |
|-----------------|------------------|
| 🌑 Muy oscura | **Corrección Gamma** (γ < 1) |
| ☀️ Muy clara | **Corrección Gamma** (γ > 1) |
| 📊 Bajo contraste | **Ecualización de Histograma** |
| 🌈 Alto rango dinámico (HDR) | **Transformación Logarítmica** |
| 🩻 Radiografía/Mamografía | **Negativo** |
| 🎨 Contraste selectivo | **Estiramiento No Lineal** |

### Ejemplos Prácticos

#### Caso 1: Foto nocturna oscura
```
Problema: Apenas se ven los detalles
Solución: python correccion_gamma.py
Parámetro por defecto: gamma = 0.3 (aclara mucho)
```

#### Caso 2: Imagen médica (rayos X)
```
Problema: Necesito invertir para mejor visualización
Solución: python transformacion_negativa.py
Resultado: Negativo de la imagen
```

#### Caso 3: Foto con neblina
```
Problema: Colores apagados, bajo contraste
Solución: python ecualizacion_histograma.py
Resultado: Contraste mejorado dramáticamente
```

#### Caso 4: Imagen HDR o espectro
```
Problema: Detalles oscuros perdidos, altas luces dominan
Solución: python transformacion_log.py
Resultado: Detalles en sombras visibles
```

## 📂 Estructura de Resultados

Cada técnica genera su carpeta:

```
nombre_tecnica/
└── nombre_imagen/
    ├── imagen_procesada.png      # Resultado visual
    ├── metricas_*.txt            # Números detallados
    └── visualizacion_*.png       # Comparación 6 paneles
```

**Ejemplo:**
```
correcciones_gamma/
└── imagen_1_3219/
    ├── imagen_corregida_gamma.png
    ├── metricas_gamma.txt
    └── visualizacion_gamma.png
```

## 📊 Interpretar Resultados

### Archivo `metricas_*.txt`

Busca estas líneas clave:

```
SSIM: 0.8500
  → 0.85 = Buena similitud con original
  → Imagen mejorada sin deformarse mucho

SNR: 15.32 dB
  → >10 dB = Buena calidad
  → >20 dB = Excelente

Δ Desviación estándar: +0.0524
  → Positivo = Contraste mejorado ✓
  → Negativo = Contraste reducido ✗
```

### Archivo `visualizacion_*.png`

**6 Paneles Explicados:**

1. **Superior Izquierda**: Curva matemática de la transformación
2. **Superior Centro**: Tu imagen original
3. **Superior Derecha**: Imagen procesada (resultado)
4. **Inferior Izquierda**: Histogramas comparados
5. **Inferior Centro**: Diferencia absoluta (dónde cambió)
6. **Inferior Derecha**: Tabla de números (métricas)

## ⚙️ Modificar Parámetros

### Corrección Gamma

Abrir `correccion_gamma.py`, buscar línea ~200:

```python
gamma = 0.3  # ← Cambiar este valor
```

**Valores sugeridos:**
- `gamma = 0.2`: Aclara mucho (fotos muy oscuras)
- `gamma = 0.5`: Aclara moderadamente
- `gamma = 1.0`: Sin cambio (identidad)
- `gamma = 2.0`: Oscurece moderadamente
- `gamma = 3.0`: Oscurece mucho (fotos sobreexpuestas)

### Transformación Logarítmica

```python
c = 1.0  # ← Constante de escala
```

**Valores sugeridos:**
- `c = 0.5`: Efecto más sutil
- `c = 1.0`: Estándar (recomendado)
- `c = 1.5`: Efecto más pronunciado

### Estiramiento No Lineal

```python
K = 0.15  # ← Punto medio (dónde estirar más)
e = 1.5   # ← Pendiente (qué tan abrupto)
```

**Combinaciones:**
- Realzar sombras: `K = 0.1`, `e = 2.0`
- Realzar medios tonos: `K = 0.5`, `e = 1.5`
- Realzar altas luces: `K = 0.9`, `e = 2.0`

## 🚨 Solución de Problemas

### Error: "No se encontraron imágenes PNG"
```
✓ Verificar que hay archivos .png en imagenes_seleccionadas/
✓ Convertir JPG a PNG si es necesario
✓ Comprobar que la carpeta existe
```

### Error: "ValueError: win_size exceeds image extent"
```
✓ Tu imagen es muy pequeña (<7×7 píxeles)
✓ Usar imagen más grande
✓ O el módulo image_utils.py ajusta automáticamente
```

### Resultado: Imagen muy ruidosa
```
✓ La técnica está amplificando ruido existente
✓ Usar parámetros más suaves (gamma más cercano a 1)
✓ Aplicar filtro de suavizado antes
```

### Resultado: No se ve diferencia
```
✓ Verificar parámetros (¿gamma = 1.0?)
✓ Imagen original ya bien expuesta
✓ Revisar archivo de métricas para confirmar cambios
```

## 💡 Tips y Trucos

### Comparar Múltiples Técnicas

1. Ejecutar todas las técnicas:
   ```bash
   python ejecutar_procesamiento_completo.py
   ```

2. Revisar carpeta `procesamiento_completo/` donde están consolidados todos los resultados por imagen

3. Comparar visualmente las carpetas de cada técnica

### Procesamiento Batch

El sistema procesa automáticamente TODAS las imágenes en `imagenes_seleccionadas/`

Para procesar solo algunas:
1. Crear subcarpeta temporal
2. Copiar imágenes deseadas
3. Modificar ruta en el script (opcional)

### Exportar Métricas a Excel

Las métricas están en `.txt`, para convertir a Excel:

```python
# Script simple para extraer métricas
import pandas as pd
import glob

data = []
for file in glob.glob('*/*/metricas_*.txt'):
    # Leer y parsear archivo
    # Añadir a data
    pass

df = pd.DataFrame(data)
df.to_excel('metricas_consolidadas.xlsx')
```

## 📖 Recursos Adicionales

- **Documentación Técnica Completa**: `README_TECNICO.md`
- **Módulo de Utilidades**: `image_utils.py` (para programar)
- **Referencia Científica**: Gonzalez & Woods, "Digital Image Processing"

## 🎓 Casos de Uso por Disciplina

### Fotografía
- Ajuste de exposición → **Gamma**
- Recuperación de sombras → **Log**
- Contraste dramático → **Ecualización**

### Medicina
- Mamografías → **Negativo** + **Ecualización**
- Rayos X → **Estiramiento Lineal** + **Negativo**
- Resonancias → **Ecualización**

### Astronomía
- Nebulosas débiles → **Log** + **Estiramiento Lineal**
- Espectros → **Log**
- Imágenes planetarias → **Gamma** + **Estiramiento No Lineal**

### Visión por Computadora
- Preprocesamiento → **Ecualización**
- Normalización → **Estiramiento Lineal**
- Detección de bordes → **Gamma** (γ < 1 para realzar)

## 🔗 Workflow Recomendado

### Nivel Básico
1. Copiar imágenes a `imagenes_seleccionadas/`
2. Ejecutar `python ejecutar_procesamiento_completo.py`
3. Revisar resultados en carpetas de salida
4. Seleccionar la mejor técnica visualmente

### Nivel Intermedio
1. Analizar histograma de la imagen original
2. Seleccionar técnica basada en diagnóstico
3. Ejecutar técnica individual
4. Ajustar parámetros si es necesario
5. Re-ejecutar hasta obtener resultado deseado

### Nivel Avanzado
1. Usar módulo `image_utils.py` programáticamente
2. Combinar técnicas secuencialmente
3. Crear pipeline personalizado
4. Optimizar parámetros automáticamente

## ⏱️ Tiempos de Ejecución

**Imagen 1920×1080:**
- Carga: ~30 ms
- Procesamiento: ~100 ms
- Generación de visualización: ~500 ms
- **Total por imagen**: ~630 ms

**Batch de 5 imágenes:**
- 1 técnica: ~3 segundos
- Procesamiento completo (6 técnicas): ~18 segundos

## 🆘 Preguntas Frecuentes

**P: ¿Puedo usar imágenes en color?**  
R: Sí, se convierten automáticamente a escala de grises.

**P: ¿Los resultados se sobrescriben?**  
R: Sí, cada ejecución sobrescribe la carpeta de salida.

**P: ¿Cómo combino técnicas?**  
R: Ejecuta una, usa su salida como entrada para la siguiente.

**P: ¿Qué hacer si una imagen falla?**  
R: El script continúa con las demás. Revisar consola para error.

**P: ¿Puedo procesar videos?**  
R: No directamente. Extraer frames primero con FFmpeg.

## 📞 Soporte

**Antes de reportar problemas:**
1. ✓ Verificar instalación de dependencias
2. ✓ Comprobar formato de imágenes
3. ✓ Revisar mensaje de error en consola
4. ✓ Consultar esta guía y `README_TECNICO.md`

**Información útil para reportar:**
- Mensaje de error completo
- Versión de Python (`python --version`)
- Dimensiones de la imagen problema
- Comando ejecutado exacto

---

*Guía actualizada: Diciembre 2025*  
*Para documentación técnica completa, ver `README_TECNICO.md`*
