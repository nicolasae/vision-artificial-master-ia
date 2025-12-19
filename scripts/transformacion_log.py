"""
Transformación Logarítmica para Imágenes
Técnica para expandir regiones oscuras y comprimir regiones claras
Fórmula: s = c * log(1 + r)
- Útil para realzar detalles en imágenes oscuras
- Comprime el rango dinámico de imágenes con alto contraste
"""

import numpy as np
import matplotlib.pyplot as plt
from PIL import Image
from skimage import io, exposure
from skimage.metrics import structural_similarity as ssim
import os
import glob


def compare_intensity_metrics(I_orig, I_proc):
    """
    Calcula y compara métricas de intensidad entre imagen original y procesada
    
    Esta función evalúa la calidad de la transformación logarítmica mediante múltiples métricas:
    - Rango dinámico: Amplitud de intensidades (max - min)
    - Desviación estándar: Variabilidad de los píxeles
    - Entropía: Medida de información/aleatoriedad de la imagen
    - SSIM: Similitud estructural entre original y procesada
    - SNR: Relación señal-ruido en decibelios
    
    Parámetros:
    -----------
    I_orig : array normalizado [0,1]
        Imagen original en formato float64 con valores entre 0 y 1
    I_proc : array normalizado [0,1]
        Imagen procesada en formato float64 con valores entre 0 y 1
    
    Retorna:
    --------
    dict : Diccionario con métricas de calidad organizadas en:
           - 'original': métricas de la imagen original
           - 'processed': métricas de la imagen procesada
           - 'ssim': índice de similitud estructural
           - 'snr': relación señal-ruido en dB
           - 'difference': diferencias entre métricas
    """
    
    # Asegurar que las imágenes estén en formato de punto flotante de doble precisión
    I_orig = I_orig.astype(np.float64)
    I_proc = I_proc.astype(np.float64)
    
    # Número de bins para el histograma
    nbins = 256
    
    # Calcular histogramas de intensidad para ambas imágenes
    hist_orig, _ = np.histogram(I_orig.ravel(), bins=nbins, range=(0, 1))
    hist_proc, _ = np.histogram(I_proc.ravel(), bins=nbins, range=(0, 1))
    
    # Normalizar histogramas para obtener distribuciones de probabilidad
    p_orig = hist_orig / I_orig.size
    p_proc = hist_proc / I_proc.size
    
    # ---- MÉTRICAS DE CALIDAD DE IMAGEN ---- #
    
    # 1. RANGO DINÁMICO
    range_orig = np.max(I_orig) - np.min(I_orig)
    range_proc = np.max(I_proc) - np.min(I_proc)
    
    # 2. DESVIACIÓN ESTÁNDAR
    std_orig = np.std(I_orig)
    std_proc = np.std(I_proc)
    
    # 3. ENTROPÍA
    entropy_orig = -np.sum(p_orig * np.log2(p_orig + np.finfo(float).eps))
    entropy_proc = -np.sum(p_proc * np.log2(p_proc + np.finfo(float).eps))
    
    # 4. SSIM (Structural Similarity Index)
    if len(I_orig.shape) == 3:
        ssim_val = ssim(I_orig, I_proc, data_range=1.0, channel_axis=2)
    else:
        ssim_val = ssim(I_orig, I_proc, data_range=1.0)
    
    # 5. SNR (Signal-to-Noise Ratio)
    signal_power = np.sum(I_proc ** 2)
    ref_power = np.sum(I_orig ** 2)
    snr_val = 10 * np.log10(signal_power / (ref_power + np.finfo(float).eps))
    
    # ---- RESULTADO ---- #
    metrics = {
        'original': {
            'range': range_orig,
            'std': std_orig,
            'entropy': entropy_orig
        },
        'processed': {
            'range': range_proc,
            'std': std_proc,
            'entropy': entropy_proc
        },
        'ssim': ssim_val,
        'snr': snr_val,
        'difference': {
            'range': range_proc - range_orig,
            'std': std_proc - std_orig,
            'entropy': entropy_proc - entropy_orig
        }
    }
    
    return metrics


def aplicar_transformacion_log_sin_normalizar(imagen_path, c=1.0, mostrar=True, output_dir=None):
    """
    Aplica transformación logarítmica sin normalización inicial (trabaja con [0,255])
    
    MÉTODO 1: Trabaja directamente con valores uint8 [0,255]
    Fórmula: s = c * log(1 + r)
    
    El logaritmo de 255 es ~5.54, por lo que el resultado está en rango [0, ~5.5]
    Se requiere reescalado a [0,255] para visualización.
    
    Parámetros:
    -----------
    imagen_path : str
        Ruta completa o relativa del archivo de imagen
    c : float, default=1.0
        Factor de escala de la transformación logarítmica
    mostrar : bool, default=True
        Si True, genera y muestra gráficas comparativas
    output_dir : str, opcional
        Directorio donde guardar resultados
    
    Retorna:
    --------
    tuple : (I_uint8, I_log_uint8)
        - I_uint8: imagen original en formato uint8 [0,255]
        - I_log_uint8: imagen transformada en formato uint8 [0,255]
    """
    
    # Validaciones
    if c <= 0:
        raise ValueError(f"El factor c debe ser > 0, se recibió: {c}")
    
    if not os.path.exists(imagen_path):
        raise FileNotFoundError(f"No se encontró la imagen: {imagen_path}")
    
    # Crear directorio de salida
    if output_dir is None:
        imagen_nombre = os.path.splitext(os.path.basename(imagen_path))[0]
        output_dir = f"resultados_{imagen_nombre}_log"
    
    os.makedirs(output_dir, exist_ok=True)
    
    try:
        # ========== PASO 1: CARGA Y PREPROCESAMIENTO DE LA IMAGEN ==========
        # Leer imagen desde el archivo usando skimage.io
        # io.imread maneja automáticamente diferentes formatos (PNG, JPG, etc.)
        I = io.imread(imagen_path)
        
        # ========== CONVERSIÓN A ESCALA DE GRISES ==========
        # La transformación logarítmica funciona mejor en imágenes de un solo canal
        # Si la imagen es RGB (3 canales), convertir a escala de grises
        if len(I.shape) == 3:
            # Conversión ponderada según estándar ITU-R BT.601
            # Rojo: 29.89%, Verde: 58.70%, Azul: 11.40%
            # El ojo humano es más sensible al verde, de ahí el mayor peso
            I = np.dot(I[...,:3], [0.2989, 0.5870, 0.1140])
            print("Imagen convertida a escala de grises")
        
        print(f"Dimensiones: {I.shape}")
        
        # ========== CONVERSIÓN A FLOAT64 SIN NORMALIZAR ==========
        # Convertir a punto flotante de doble precisión MANTENIENDO escala [0,255]
        # Esto permite cálculos precisos pero conserva el rango original
        # Diferencia clave con el método normalizado:
        #   - Aquí: uint8[0,255] -> float64[0.0,255.0]
        #   - Normalizado: uint8[0,255] -> float64[0.0,1.0]
        I = I.astype(np.float64)
        
        print(f"Rango original: [{np.min(I):.4f}, {np.max(I):.4f}]")
        
    except Exception as e:
        raise IOError(f"Error al leer la imagen: {str(e)}")
    
    # ========== PASO 2: APLICAR TRANSFORMACIÓN LOGARÍTMICA ==========
    # Fórmula: s = c * log(1 + r)
    # Donde:
    #   - s: intensidad de salida (transformada)
    #   - c: factor de escala/amplificación (normalmente 1.0)
    #   - r: intensidad de entrada (original)
    #   - log: logaritmo natural (base e)
    #
    # ¿Por qué sumamos 1?
    #   - log(0) = -∞ (indefinido matemáticamente)
    #   - log(1) = 0 (punto de partida válido)
    #   - Esto desplaza el dominio de [0,255] a [1,256]
    #
    # Comportamiento de la transformación:
    #   - Píxeles oscuros (bajos): se EXPANDEN (incrementan más)
    #   - Píxeles claros (altos): se COMPRIMEN (incrementan menos)
    #   - Ejemplo: log(1+10) ≈ 2.4, log(1+100) ≈ 4.6, log(1+255) ≈ 5.5
    #
    # Resultado esperado:
    #   - Entrada: [0, 255]
    #   - Salida: [log(1) , log(256)] = [0, 5.545]
    I_log = c * np.log(1 + I)
    
    print(f"Rango después de log: [{np.min(I_log):.4f}, {np.max(I_log):.4f}]")
    print(f"  (log(1 + 255) ≈ {np.log(256):.4f})")
    
    # ========== PASO 3: REESCALAR AL RANGO [0, 255] ==========
    # PROBLEMA: La imagen transformada tiene valores en [0, ~5.5]
    # Si intentamos visualizarla directamente, se vería completamente negra
    # porque 5.5 es mucho menor que 255
    #
    # SOLUCIÓN: Normalización Min-Max
    # Fórmula: I_scaled = (I - min(I)) / (max(I) - min(I)) * 255
    #
    # Proceso paso a paso:
    #   1. Restar el mínimo: desplaza el rango para que empiece en 0
    #   2. Dividir por (max-min): normaliza a [0,1]
    #   3. Multiplicar por 255: escala a [0,255]
    #
    # Ejemplo numérico:
    #   - Original: [0.0, 5.5]
    #   - Paso 1: [0.0, 5.5] - 0.0 = [0.0, 5.5]
    #   - Paso 2: [0.0, 5.5] / 5.5 = [0.0, 1.0]
    #   - Paso 3: [0.0, 1.0] * 255 = [0.0, 255.0]
    I_log_scaled = (I_log - np.min(I_log)) / (np.max(I_log) - np.min(I_log)) * 255
    
    # ========== PASO 4: CONVERTIR A UINT8 ==========
    # uint8 es el formato estándar para imágenes (enteros de 8 bits: 0-255)
    # Esto permite guardar y visualizar las imágenes correctamente
    I_uint8 = I.astype(np.uint8)              # Imagen original en uint8
    I_log_uint8 = I_log_scaled.astype(np.uint8)  # Imagen transformada en uint8
    
    print(f"Rango final: [{np.min(I_log_uint8)}, {np.max(I_log_uint8)}]")
    
    # Guardar imagen procesada
    imagen_log_path = os.path.join(output_dir, f'imagen_log_c{c}_sin_normalizar.png')
    io.imsave(imagen_log_path, I_log_uint8)
    print(f"\nImagen procesada guardada: {imagen_log_path}")
    
    if mostrar:
        # ========== VISUALIZACIÓN Y ANÁLISIS ==========
        
        # --- Preparar datos para visualizar la función de transformación ---
        nbins = 512  # Número de puntos para graficar la curva
        # Crear array de valores de intensidad de entrada [0, max(I)]
        r = np.linspace(0, np.max(I), nbins)
        # Calcular valores de salida aplicando la transformación logaritmica
        s = c * np.log(1 + r)
        
        # --- Calcular histogramas para comparación ---
        # Histograma: distribución de frecuencias de intensidades en la imagen
        x = np.linspace(0, 255, nbins)  # Eje X para graficar (intensidades)
        
        # Calcular histogramas de ambas imágenes
        # bins=nbins: divide el rango en 512 compartimentos
        # range=(0,255): considera solo intensidades entre 0 y 255
        h_orig, _ = np.histogram(I_uint8.ravel(), bins=nbins, range=(0, 255))
        h_log, _ = np.histogram(I_log_uint8.ravel(), bins=nbins, range=(0, 255))
        
        # Normalizar histogramas: convertir frecuencias absolutas a relativas
        # Dividir por el número total de píxeles para obtener probabilidades
        h_orig = h_orig / I_uint8.size
        h_log = h_log / I_log_uint8.size
        
        # --- Crear figura con 6 subgráficas (3 filas x 2 columnas) ---
        fig = plt.figure(figsize=(14, 10))
        
        # SUBPLOT 1: Función de transformación logarítmica
        # Muestra cómo se mapean las intensidades de entrada a salida
        plt.subplot(3, 2, 1)
        # Curva azul: transformación logarítmica s = c*log(1+r)
        plt.plot(r, s, 'b-', linewidth=2, label='s = c*log(1+r)')
        # Línea roja punteada: transformación identidad s = r (sin cambios)
        # Sirve como referencia para ver cuánto difiere la transformación
        plt.plot(r, r, 'r--', linewidth=1, label='s = r (identidad)')
        plt.xlabel('Valor de Intensidad Original (r)')
        plt.ylabel('Valor de Intensidad Transformado (s)')
        plt.title(f'Función de Transformación Logarítmica (c={c})')
        plt.legend()
        plt.grid(True)
        # OBSERVACIÓN: La curva azul por encima de la roja indica que
        # los valores bajos se incrementan más (aclara zonas oscuras)
        
        # SUBPLOT 2: Imagen original
        plt.subplot(3, 2, 2)
        plt.imshow(I_uint8, cmap='gray')  # cmap='gray' para escala de grises
        plt.title('Imagen Original')
        plt.axis('off')  # Ocultar ejes para mejor visualización
        
        # SUBPLOT 4: Imagen transformada (posición 4 en grid 3x2)
        plt.subplot(3, 2, 4)
        plt.imshow(I_log_uint8, cmap='gray')
        plt.title('Imagen con Transformación Log')
        plt.axis('off')
        # RESULTADO ESPERADO: Detalles más visibles en regiones oscuras
        
        # SUBPLOT 5: Histograma de la imagen original
        # Muestra la distribución de intensidades antes de la transformación
        plt.subplot(3, 2, 5)
        plt.plot(x, h_orig, 'k-')  # 'k-' = línea negra continua
        plt.title('Histograma Original')
        plt.xlabel('Valor de Intensidad')
        plt.ylabel('Frecuencia')
        plt.xlim([0, 255])
        plt.grid(True)
        
        # SUBPLOT 6: Histograma de la imagen transformada
        # Muestra cómo se redistribuyeron las intensidades
        plt.subplot(3, 2, 6)
        plt.plot(x, h_log, 'r-')  # 'r-' = línea roja continua
        plt.title('Histograma Log')
        plt.xlabel('Valor de Intensidad')
        plt.ylabel('Frecuencia')
        plt.xlim([0, 255])
        plt.grid(True)
        # OBSERVACIÓN: El histograma transformado suele estar más distribuido
        # hacia intensidades más altas (imagen más clara)
        
        plt.tight_layout()
        vis_path = os.path.join(output_dir, 'visualizacion_sin_normalizar.png')
        plt.savefig(vis_path, dpi=150, bbox_inches='tight')
        print(f"Visualización guardada: {vis_path}")
        plt.show()
    
    return I_uint8, I_log_uint8


def aplicar_transformacion_log_normalizada(imagen_path, c=1.0, mostrar=True, output_dir=None):
    """
    Aplica transformación logarítmica con normalización [0,1]
    
    MÉTODO 2 (RECOMENDADO): Normaliza primero a [0,1], luego aplica log
    Fórmula: s = c * log(1 + r), donde r ∈ [0,1]
    
    El logaritmo de (1+1) = log(2) ≈ 0.693, resultado en rango [0, ~0.69]
    Se reescala a [0,255] para visualización.
    
    VENTAJAS:
    - Matemáticamente más limpio
    - Mejor control numérico
    - Resultados más predecibles
    
    Parámetros:
    -----------
    imagen_path : str
        Ruta completa o relativa del archivo de imagen
    c : float, default=1.0
        Factor de escala de la transformación logarítmica
    mostrar : bool, default=True
        Si True, genera y muestra gráficas comparativas
    output_dir : str, opcional
        Directorio donde guardar resultados
    
    Retorna:
    --------
    tuple : (I, I_log, metrics)
        - I: imagen original normalizada [0,1]
        - I_log: imagen transformada normalizada [0,1]
        - metrics: diccionario con métricas de calidad
    """
    
    # Validaciones
    if c <= 0:
        raise ValueError(f"El factor c debe ser > 0, se recibió: {c}")
    
    if not os.path.exists(imagen_path):
        raise FileNotFoundError(f"No se encontró la imagen: {imagen_path}")
    
    # Crear directorio de salida
    if output_dir is None:
        imagen_nombre = os.path.splitext(os.path.basename(imagen_path))[0]
        output_dir = f"resultados_{imagen_nombre}_log"
    
    os.makedirs(output_dir, exist_ok=True)
    
    try:
        # PASO 1: Leer imagen
        I = io.imread(imagen_path)
        
        # Convertir a escala de grises si es RGB
        if len(I.shape) == 3:
            I = np.dot(I[...,:3], [0.2989, 0.5870, 0.1140])
            print("Imagen convertida a escala de grises")
        
        print(f"Dimensiones: {I.shape}")
        print(f"Rango original (uint8): [{np.min(I)}, {np.max(I)}]")
        
    except Exception as e:
        raise IOError(f"Error al leer la imagen: {str(e)}")
    
    # ========== PASO 2: NORMALIZAR A [0,1] ==========
    # VENTAJA DEL MÉTODO NORMALIZADO:
    # Al trabajar con valores en [0,1], los cálculos son más limpios y predecibles
    # Comparación:
    #   - Sin normalizar: log(1 + 255) ≈ 5.545
    #   - Normalizado: log(1 + 1) = log(2) ≈ 0.693
    #
    # Conversión: uint8[0,255] -> float64[0.0,1.0]
    I = I.astype(np.float64) / 255.0
    print(f"Rango normalizado: [{np.min(I):.4f}, {np.max(I):.4f}]")
    
    # ========== PASO 3: APLICAR TRANSFORMACIÓN LOGARÍTMICA ==========
    # Fórmula: s = c * log(1 + r), donde r ∈ [0,1]
    #
    # Comportamiento con valores normalizados:
    #   - log(1 + 0.0) = log(1) = 0.0 (negro permanece negro)
    #   - log(1 + 0.1) ≈ 0.095 (incremento del 95% para tonos oscuros)
    #   - log(1 + 0.5) ≈ 0.405 (incremento del 81%)
    #   - log(1 + 1.0) = log(2) ≈ 0.693 (incremento del 69% para blanco)
    #
    # NOTA: Los valores bajos (oscuros) aumentan proporcionalmente MÁS
    # que los valores altos (claros), logrando el efecto de aclarado
    I_log = c * np.log(1 + I)
    
    print(f"Rango después de log: [{np.min(I_log):.4f}, {np.max(I_log):.4f}]")
    print(f"  (log(1 + 1) = log(2) ≈ {np.log(2):.4f})")
    
    # ========== PASO 4: CALCULAR MÉTRICAS ANTES DE REESCALAR ==========
    # Es importante calcular métricas con valores normalizados [0,1]
    # para que sean comparables entre original y procesada
    #
    # Primero reescalamos I_log a [0,1] usando normalización Min-Max
    # Esto es necesario porque I_log está en [0, ~0.69], no en [0,1]
    I_log_normalized = (I_log - np.min(I_log)) / (np.max(I_log) - np.min(I_log))
    
    # Calcular métricas: SSIM, SNR, entropía, rango, desviación estándar
    metrics = compare_intensity_metrics(I, I_log_normalized)
    
    # ========== PASO 5: REESCALAR A [0, 255] PARA VISUALIZACIÓN ==========
    # Aunque I_log_normalized ya está en [0,1], necesitamos convertir a uint8
    # para guardar como imagen y visualizar correctamente
    #
    # Proceso: [0,1] -> [0,255] -> uint8
    I_log_scaled = I_log_normalized * 255
    I_log_uint8 = I_log_scaled.astype(np.uint8)
    
    print(f"\nRango final: [{np.min(I_log_uint8)}, {np.max(I_log_uint8)}]")
    
    # Mostrar métricas
    print("\n=== MÉTRICAS DE CALIDAD ===")
    print("Original:")
    print(f"  Range: {metrics['original']['range']:.4f}")
    print(f"  Std: {metrics['original']['std']:.4f}")
    print(f"  Entropy: {metrics['original']['entropy']:.4f}")
    
    print("\nProcesada:")
    print(f"  Range: {metrics['processed']['range']:.4f}")
    print(f"  Std: {metrics['processed']['std']:.4f}")
    print(f"  Entropy: {metrics['processed']['entropy']:.4f}")
    
    print(f"\nSSIM: {metrics['ssim']:.4f}")
    print(f"SNR: {metrics['snr']:.4f} dB")
    
    # Guardar imagen procesada
    imagen_log_path = os.path.join(output_dir, f'imagen_log_c{c}_normalizada.png')
    io.imsave(imagen_log_path, I_log_uint8)
    print(f"\nImagen procesada guardada: {imagen_log_path}")
    
    # Guardar métricas
    metrics_path = os.path.join(output_dir, 'metricas_log.txt')
    with open(metrics_path, 'w', encoding='utf-8') as f:
        f.write(f"Transformación Logarítmica (c = {c}) - Método Normalizado\n")
        f.write("=" * 60 + "\n")
        f.write(f"Archivo: {os.path.basename(imagen_path)}\n")
        f.write(f"Dimensiones: {I.shape}\n")
        f.write(f"Factor de escala (c): {c}\n\n")
        
        f.write("IMAGEN ORIGINAL:\n")
        f.write(f"  Rango dinámico: {metrics['original']['range']:.4f}\n")
        f.write(f"  Desviación estándar: {metrics['original']['std']:.4f}\n")
        f.write(f"  Entropía: {metrics['original']['entropy']:.4f}\n\n")
        
        f.write("IMAGEN PROCESADA:\n")
        f.write(f"  Rango dinámico: {metrics['processed']['range']:.4f}\n")
        f.write(f"  Desviación estándar: {metrics['processed']['std']:.4f}\n")
        f.write(f"  Entropía: {metrics['processed']['entropy']:.4f}\n\n")
        
        f.write("MÉTRICAS DE CALIDAD:\n")
        f.write(f"  SSIM: {metrics['ssim']:.4f} (1.0 = idénticas)\n")
        f.write(f"  SNR: {metrics['snr']:.4f} dB\n\n")
        
        f.write("DIFERENCIAS (Procesada - Original):\n")
        f.write(f"  Δ Rango: {metrics['difference']['range']:+.4f}\n")
        f.write(f"  Δ Desviación estándar: {metrics['difference']['std']:+.4f}\n")
        f.write(f"  Δ Entropía: {metrics['difference']['entropy']:+.4f}\n\n")
        
        f.write("INTERPRETACIÓN:\n")
        f.write("  La transformación logarítmica:\n")
        f.write("  - Expande regiones oscuras (aclara detalles)\n")
        f.write("  - Comprime regiones claras\n")
        f.write("  - Útil para imágenes con alto rango dinámico\n")
    
    print(f"Métricas guardadas: {metrics_path}")
    
    if mostrar:
        # Visualizar función de transformación
        nbins = 512
        r = np.linspace(0, 1, nbins)
        s = c * np.log(1 + r)
        
        # Calcular histogramas
        x = np.linspace(0, 1, nbins)
        h_orig, _ = np.histogram(I.ravel(), bins=nbins, range=(0, 1))
        h_log, _ = np.histogram(I_log_normalized.ravel(), bins=nbins, range=(0, 1))
        
        # Normalizar histogramas
        h_orig = h_orig / I.size
        h_log = h_log / I_log_normalized.size
        
        # Crear visualización completa
        fig = plt.figure(figsize=(14, 10))
        
        # Función de transformación
        plt.subplot(3, 2, 1)
        plt.plot(r, s, 'b-', linewidth=2, label='s = c*log(1+r)')
        plt.plot(r, r, 'r--', linewidth=1, label='s = r (identidad)')
        plt.xlabel('Valor de Intensidad Original (r)')
        plt.ylabel('Valor de Intensidad Transformado (s)')
        plt.title(f'Función de Transformación Logarítmica (c={c})')
        plt.legend()
        plt.grid(True)
        plt.xlim([0, 1])
        
        # Imagen original
        plt.subplot(3, 2, 2)
        plt.imshow((I * 255).astype(np.uint8), cmap='gray')
        plt.title('Imagen Original')
        plt.axis('off')
        
        # Imagen transformada
        plt.subplot(3, 2, 4)
        plt.imshow(I_log_uint8, cmap='gray')
        plt.title('Imagen con Transformación Log')
        plt.axis('off')
        
        # Histograma original
        plt.subplot(3, 2, 5)
        plt.plot(x, h_orig, 'k-')
        plt.title('Histograma Original')
        plt.xlabel('Valor de Intensidad')
        plt.ylabel('Frecuencia')
        plt.xlim([0, 1])
        plt.grid(True)
        
        # Histograma transformado
        plt.subplot(3, 2, 6)
        plt.plot(x, h_log, 'r-')
        plt.title('Histograma Log')
        plt.xlabel('Valor de Intensidad')
        plt.ylabel('Frecuencia')
        plt.xlim([0, 1])
        plt.grid(True)
        
        plt.tight_layout()
        vis_path = os.path.join(output_dir, 'visualizacion_normalizada.png')
        plt.savefig(vis_path, dpi=150, bbox_inches='tight')
        print(f"Visualización guardada: {vis_path}")
        plt.show()
    
    return I, I_log_normalized, metrics


# ============================================================================
# BLOQUE PRINCIPAL DE EJECUCIÓN
# ============================================================================
# Este bloque se ejecuta solo cuando el script se corre directamente
# (no cuando se importa como módulo en otro script)
if __name__ == "__main__":
    
    # ========== CONFIGURACIÓN DE DIRECTORIOS ==========
    imagenes_dir = 'imagenes_seleccionadas'  # Carpeta con imágenes de entrada
    
    # Crear carpeta principal de salida con NOMBRE FIJO
    # exist_ok=True permite sobrescribir resultados anteriores sin error
    carpeta_principal = "transformaciones_log"
    os.makedirs(carpeta_principal, exist_ok=True)
    
    print("=" * 70)
    print(f"CARPETA PRINCIPAL DE RESULTADOS: {carpeta_principal}")
    print("=" * 70 + "\n")
    
    # ========== VERIFICAR EXISTENCIA DEL DIRECTORIO DE ENTRADA ==========
    if os.path.exists(imagenes_dir):
        # Buscar todas las imágenes en formatos comunes (PNG, JPG, JPEG)
        # glob.glob retorna lista de rutas que coinciden con el patrón
        # Se concatenan las búsquedas de los 3 formatos
        imagenes = glob.glob(os.path.join(imagenes_dir, '*.png')) + \
                   glob.glob(os.path.join(imagenes_dir, '*.jpg')) + \
                   glob.glob(os.path.join(imagenes_dir, '*.jpeg'))
        
        if imagenes:
            print(f"Encontradas {len(imagenes)} imágenes para procesar\n")
            
            # ========== ITERAR SOBRE CADA IMAGEN ==========
            # enumerate(imagenes, 1) proporciona índice comenzando en 1 para mejor legibilidad
            for idx, imagen_path in enumerate(imagenes, 1):
                # Extraer nombre base de la imagen sin extensión
                # os.path.basename: obtiene solo el nombre del archivo (sin ruta)
                # os.path.splitext: separa nombre de la extensión
                imagen_nombre = os.path.splitext(os.path.basename(imagen_path))[0]
                
                # Crear subcarpeta específica para esta imagen
                # Estructura: transformaciones_log/imagen_1_3219/
                output_dir = os.path.join(carpeta_principal, imagen_nombre)
                
                # ========== MOSTRAR PROGRESO EN CONSOLA ==========
                print("=" * 70)
                print(f"[{idx}/{len(imagenes)}] Procesando: {os.path.basename(imagen_path)}")
                print(f"Carpeta de salida: {output_dir}")
                print("=" * 70)
                
                # ========== MÉTODO 1: SIN NORMALIZACIÓN [0,255] ==========
                # Este método trabaja directamente con valores enteros [0,255]
                # Resultado: [0, ~5.5] -> reescalado a [0,255]
                # Ventaja: Más intuitivo para principiantes
                # Desventaja: Rangos numéricos menos manejables
                print("\nMÉTODO 1: Transformación log sin normalización [0,255]")
                print("-" * 70)
                I_uint8, I_log_uint8 = aplicar_transformacion_log_sin_normalizar(
                    imagen_path, c=1.0, mostrar=False, output_dir=output_dir
                )
                
                # ========== MÉTODO 2: CON NORMALIZACIÓN [0,1] (RECOMENDADO) ==========
                # Este método normaliza primero a [0,1], luego aplica log
                # Resultado: [0, ~0.69] -> reescalado a [0,1] -> [0,255]
                # Ventaja: Matemáticamente más limpio, mejor control numérico
                # Desventaja: Requiere paso adicional de normalización
                print("\nMÉTODO 2: Transformación log con normalización [0,1]")
                print("-" * 70)
                I, I_log, metrics = aplicar_transformacion_log_normalizada(
                    imagen_path, c=1.0, mostrar=False, output_dir=output_dir
                )
                
                # ========== CONFIRMACIÓN DE PROCESAMIENTO ==========
                print(f"\n✓ Procesamiento completado para {os.path.basename(imagen_path)}")
                print(f"  Resultados guardados en: {output_dir}/\n")
            
            print("\n" + "=" * 70)
            print(f"✓ TODAS LAS IMÁGENES PROCESADAS")
            print(f"  Carpeta principal: {carpeta_principal}/")
            print(f"  Total de imágenes: {len(imagenes)}")
            print("=" * 70)
        else:
            print(f"No se encontraron imágenes en '{imagenes_dir}'")
    else:
        print(f"La carpeta '{imagenes_dir}' no existe.")
        print("Por favor, ejecuta primero 'analizar_imagenes.py' para descargar imágenes.")
