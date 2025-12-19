"""
Ecualización de Histograma para Imágenes
Técnica para mejorar el contraste mediante redistribución uniforme de intensidades
- Distribuye las intensidades de manera más uniforme
- Realza el contraste global de la imagen
- Útil para imágenes con histogramas concentrados en rangos estrechos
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
    
    Esta función evalúa la calidad de la ecualización de histograma mediante múltiples métricas:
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


def aplicar_ecualizacion_histograma(imagen_path, mostrar=True, output_dir=None):
    """
    Aplica ecualización de histograma para mejorar el contraste de la imagen
    
    TÉCNICA: Ecualización de Histograma (Histogram Equalization)
    Redistribuye las intensidades de píxeles para que el histograma sea más uniforme.
    Esto maximiza el uso del rango dinámico disponible y mejora el contraste global.
    
    ALGORITMO:
    1. Calcular histograma de la imagen original
    2. Calcular función de distribución acumulativa (CDF)
    3. Normalizar CDF para mapear a rango [0, 255]
    4. Aplicar transformación: s = CDF(r) * 255
    
    VENTAJAS:
    - Mejora automática del contraste
    - No requiere parámetros de ajuste
    - Funciona bien con imágenes de bajo contraste
    
    DESVENTAJAS:
    - Puede sobre-amplificar ruido
    - Puede alterar apariencia natural
    - No preserva brillo local
    
    Parámetros:
    -----------
    imagen_path : str
        Ruta completa o relativa del archivo de imagen
    mostrar : bool, default=True
        Si True, genera y muestra gráficas comparativas
    output_dir : str, opcional
        Directorio donde guardar resultados
    
    Retorna:
    --------
    tuple : (I, I_eq, T, metrics)
        - I: imagen original normalizada [0,1]
        - I_eq: imagen ecualizada normalizada [0,1]
        - T: función de transformación (mapping)
        - metrics: diccionario con métricas de calidad
    """
    
    # Validaciones
    if not os.path.exists(imagen_path):
        raise FileNotFoundError(f"No se encontró la imagen: {imagen_path}")
    
    # Crear directorio de salida
    if output_dir is None:
        imagen_nombre = os.path.splitext(os.path.basename(imagen_path))[0]
        output_dir = f"resultados_{imagen_nombre}_ecualizacion"
    
    os.makedirs(output_dir, exist_ok=True)
    
    try:
        # ========== PASO 1: LEER Y PREPARAR IMAGEN ==========
        I = io.imread(imagen_path)
        
        # Convertir a escala de grises si es RGB
        # La ecualización funciona mejor en imágenes de un solo canal
        if len(I.shape) == 3:
            # Conversión ponderada según estándar ITU-R BT.601
            I = np.dot(I[...,:3], [0.2989, 0.5870, 0.1140])
            print("Imagen convertida a escala de grises")
        
        print(f"Dimensiones: {I.shape}")
        print(f"Rango original (uint8): [{np.min(I)}, {np.max(I)}]")
        
        # Asegurar que la imagen esté en uint8 [0,255]
        I_uint8 = I.astype(np.uint8)
        
    except Exception as e:
        raise IOError(f"Error al leer la imagen: {str(e)}")
    
    # ========== PASO 2: APLICAR ECUALIZACIÓN DE HISTOGRAMA ==========
    # exposure.equalize_hist de scikit-image es equivalente a histeq de MATLAB
    # Parámetros:
    #   - nbins: número de bins del histograma (256 para 8 bits)
    # Retorna:
    #   - I_eq: imagen ecualizada en rango [0,1]
    
    print("\nAplicando ecualización de histograma...")
    
    # Normalizar a [0,1] para scikit-image
    I_normalized = I_uint8.astype(np.float64) / 255.0
    
    # Aplicar ecualización
    I_eq = exposure.equalize_hist(I_normalized, nbins=256)
    
    # Convertir a uint8 para visualización
    I_eq_uint8 = (I_eq * 255).astype(np.uint8)
    
    print(f"Rango ecualizado: [{np.min(I_eq_uint8)}, {np.max(I_eq_uint8)}]")
    
    # ========== PASO 3: CALCULAR FUNCIÓN DE TRANSFORMACIÓN ==========
    # La función de transformación T mapea intensidades originales a ecualizadas
    # Esto se obtiene de la CDF (Cumulative Distribution Function)
    
    # Calcular histograma de la imagen original
    hist_orig, bins = np.histogram(I_uint8.ravel(), bins=256, range=(0, 256))
    
    # Calcular CDF (integral del histograma normalizado)
    cdf = hist_orig.cumsum()  # Suma acumulativa
    
    # Normalizar CDF para que esté en rango [0, 1]
    # Ignorar valores de cdf que son 0 (píxeles no presentes)
    cdf_normalized = cdf / cdf[-1]  # Dividir por el valor máximo
    
    # La función de transformación T mapea cada intensidad de entrada
    # a su valor acumulado normalizado
    T = cdf_normalized
    
    # ========== PASO 4: CALCULAR MÉTRICAS ==========
    metrics = compare_intensity_metrics(I_normalized, I_eq)
    
    print("\n=== MÉTRICAS DE CALIDAD ===")
    print("Original:")
    print(f"  Range: {metrics['original']['range']:.4f}")
    print(f"  Std: {metrics['original']['std']:.4f}")
    print(f"  Entropy: {metrics['original']['entropy']:.4f}")
    
    print("\nEcualizada:")
    print(f"  Range: {metrics['processed']['range']:.4f}")
    print(f"  Std: {metrics['processed']['std']:.4f}")
    print(f"  Entropy: {metrics['processed']['entropy']:.4f}")
    
    print(f"\nSSIM: {metrics['ssim']:.4f}")
    print(f"SNR: {metrics['snr']:.4f} dB")
    
    # ========== PASO 5: GUARDAR RESULTADOS ==========
    
    # Guardar imagen ecualizada
    imagen_eq_path = os.path.join(output_dir, 'imagen_ecualizada.png')
    io.imsave(imagen_eq_path, I_eq_uint8)
    print(f"\nImagen ecualizada guardada: {imagen_eq_path}")
    
    # Guardar métricas
    metrics_path = os.path.join(output_dir, 'metricas_ecualizacion.txt')
    with open(metrics_path, 'w', encoding='utf-8') as f:
        f.write("Ecualización de Histograma\n")
        f.write("=" * 60 + "\n")
        f.write(f"Archivo: {os.path.basename(imagen_path)}\n")
        f.write(f"Dimensiones: {I.shape}\n\n")
        
        f.write("IMAGEN ORIGINAL:\n")
        f.write(f"  Rango dinámico: {metrics['original']['range']:.4f}\n")
        f.write(f"  Desviación estándar: {metrics['original']['std']:.4f}\n")
        f.write(f"  Entropía: {metrics['original']['entropy']:.4f}\n\n")
        
        f.write("IMAGEN ECUALIZADA:\n")
        f.write(f"  Rango dinámico: {metrics['processed']['range']:.4f}\n")
        f.write(f"  Desviación estándar: {metrics['processed']['std']:.4f}\n")
        f.write(f"  Entropía: {metrics['processed']['entropy']:.4f}\n\n")
        
        f.write("MÉTRICAS DE CALIDAD:\n")
        f.write(f"  SSIM: {metrics['ssim']:.4f} (1.0 = idénticas)\n")
        f.write(f"  SNR: {metrics['snr']:.4f} dB\n\n")
        
        f.write("DIFERENCIAS (Ecualizada - Original):\n")
        f.write(f"  Δ Rango: {metrics['difference']['range']:+.4f}\n")
        f.write(f"  Δ Desviación estándar: {metrics['difference']['std']:+.4f}\n")
        f.write(f"  Δ Entropía: {metrics['difference']['entropy']:+.4f}\n\n")
        
        f.write("INTERPRETACIÓN:\n")
        f.write("  La ecualización de histograma:\n")
        f.write("  - Redistribuye intensidades uniformemente\n")
        f.write("  - Mejora el contraste global\n")
        f.write("  - Maximiza el uso del rango dinámico\n")
        f.write("  - Útil para imágenes con bajo contraste\n")
    
    print(f"Métricas guardadas: {metrics_path}")
    
    # ========== PASO 6: VISUALIZACIÓN ==========
    if mostrar:
        # Calcular histogramas para visualización
        nbins = 512
        x = np.linspace(0, 255, nbins)
        
        h_orig, _ = np.histogram(I_uint8.ravel(), bins=nbins, range=(0, 256))
        h_eq, _ = np.histogram(I_eq_uint8.ravel(), bins=nbins, range=(0, 256))
        
        # Normalizar histogramas
        h_orig = h_orig / I_uint8.size
        h_eq = h_eq / I_eq_uint8.size
        
        # Crear visualización completa
        fig = plt.figure(figsize=(14, 10))
        
        # SUBPLOT 1: Función de transformación (CDF)
        plt.subplot(3, 2, 1)
        r_vals = np.linspace(0, 255, 256)
        plt.plot(r_vals, T * 255, 'k-', linewidth=2)
        plt.plot(r_vals, r_vals, 'r--', linewidth=1, label='Identidad (sin cambio)')
        plt.xlabel('Intensidad de entrada (r)')
        plt.ylabel('Intensidad transformada (s)')
        plt.title('Función de Transformación (CDF normalizada)')
        plt.grid(True)
        plt.xlim([0, 255])
        plt.ylim([0, 255])
        plt.legend()
        plt.gca().set_aspect('equal')
        
        # SUBPLOT 2: Imagen original
        plt.subplot(3, 2, 2)
        plt.imshow(I_uint8, cmap='gray')
        plt.title('Imagen Original (Atenuada)')
        plt.axis('off')
        
        # SUBPLOT 4: Imagen ecualizada
        plt.subplot(3, 2, 4)
        plt.imshow(I_eq_uint8, cmap='gray')
        plt.title('Imagen Ecualizada')
        plt.axis('off')
        
        # SUBPLOT 5: Histograma original
        plt.subplot(3, 2, 5)
        plt.plot(x, h_orig, 'b-')
        plt.title('Histograma Original (Atenuado)')
        plt.xlabel('Valor de Intensidad')
        plt.ylabel('Frecuencia')
        plt.xlim([0, 255])
        plt.grid(True)
        
        # SUBPLOT 6: Histograma ecualizado
        plt.subplot(3, 2, 6)
        plt.plot(x, h_eq, 'k-')
        plt.title('Histograma Ecualizado')
        plt.xlabel('Valor de Intensidad')
        plt.ylabel('Frecuencia')
        plt.xlim([0, 255])
        plt.grid(True)
        
        plt.tight_layout()
        vis_path = os.path.join(output_dir, 'visualizacion_ecualizacion.png')
        plt.savefig(vis_path, dpi=150, bbox_inches='tight')
        print(f"Visualización guardada: {vis_path}")
        plt.show()
    
    return I_normalized, I_eq, T, metrics


# ============================================================================
# BLOQUE PRINCIPAL DE EJECUCIÓN
# ============================================================================
if __name__ == "__main__":
    
    # ========== CONFIGURACIÓN DE DIRECTORIOS ==========
    imagenes_dir = 'imagenes_seleccionadas'
    
    # Crear carpeta principal de salida con NOMBRE FIJO
    carpeta_principal = "ecualizacion_histograma"
    os.makedirs(carpeta_principal, exist_ok=True)
    
    print("=" * 70)
    print(f"CARPETA PRINCIPAL DE RESULTADOS: {carpeta_principal}")
    print("=" * 70 + "\n")
    
    # ========== VERIFICAR EXISTENCIA DEL DIRECTORIO DE ENTRADA ==========
    if os.path.exists(imagenes_dir):
        # Buscar todas las imágenes en formatos comunes
        imagenes = glob.glob(os.path.join(imagenes_dir, '*.png')) + \
                   glob.glob(os.path.join(imagenes_dir, '*.jpg')) + \
                   glob.glob(os.path.join(imagenes_dir, '*.jpeg'))
        
        if imagenes:
            print(f"Encontradas {len(imagenes)} imágenes para procesar\n")
            
            # ========== ITERAR SOBRE CADA IMAGEN ==========
            for idx, imagen_path in enumerate(imagenes, 1):
                imagen_nombre = os.path.splitext(os.path.basename(imagen_path))[0]
                output_dir = os.path.join(carpeta_principal, imagen_nombre)
                
                print("=" * 70)
                print(f"[{idx}/{len(imagenes)}] Procesando: {os.path.basename(imagen_path)}")
                print(f"Carpeta de salida: {output_dir}")
                print("=" * 70)
                
                # Aplicar ecualización de histograma
                I, I_eq, T, metrics = aplicar_ecualizacion_histograma(
                    imagen_path, mostrar=False, output_dir=output_dir
                )
                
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
