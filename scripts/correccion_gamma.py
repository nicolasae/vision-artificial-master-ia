"""
Corrección Gamma para Imágenes
Técnica para ajustar la luminosidad de imágenes mediante transformación no lineal
- gamma < 1: expande regiones oscuras (aclara la imagen)
- gamma > 1: expande regiones claras (oscurece la imagen)
"""

import numpy as np
import matplotlib.pyplot as plt
from PIL import Image
from skimage import io, exposure
from skimage.metrics import structural_similarity as ssim
import os


def compare_intensity_metrics(I_orig, I_proc):
    """
    Calcula y compara métricas de intensidad entre imagen original y procesada
    
    Esta función evalúa la calidad de la transformación gamma mediante múltiples métricas:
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
    # Esto es necesario para cálculos precisos de métricas
    I_orig = I_orig.astype(np.float64)
    I_proc = I_proc.astype(np.float64)
    
    # Número de bins (compartimentos) para el histograma
    # 256 bins para obtener una distribución detallada de intensidades
    nbins = 256
    
    # Calcular histogramas de intensidad para ambas imágenes
    # ravel() convierte la matriz de imagen en un vector 1D
    # range=(0, 1) especifica el rango de valores a considerar
    hist_orig, _ = np.histogram(I_orig.ravel(), bins=nbins, range=(0, 1))
    hist_proc, _ = np.histogram(I_proc.ravel(), bins=nbins, range=(0, 1))
    
    # Normalizar histogramas para obtener distribuciones de probabilidad
    # Dividir por el número total de píxeles para obtener frecuencias relativas
    p_orig = hist_orig / I_orig.size
    p_proc = hist_proc / I_proc.size
    
    # ---- MÉTRICAS DE CALIDAD DE IMAGEN ---- #
    
    # 1. RANGO DINÁMICO: Diferencia entre intensidad máxima y mínima
    #    Valores más altos indican mayor contraste en la imagen
    range_orig = np.max(I_orig) - np.min(I_orig)
    range_proc = np.max(I_proc) - np.min(I_proc)
    
    # 2. DESVIACIÓN ESTÁNDAR: Mide la dispersión de los valores de píxeles
    #    Valores altos indican mayor variabilidad (contraste)
    std_orig = np.std(I_orig)
    std_proc = np.std(I_proc)
    
    # 3. ENTROPÍA: Mide la cantidad de información en la imagen
    #    Fórmula: H = -Σ p(i) * log2(p(i))
    #    Valores más altos indican mayor complejidad/detalle
    #    eps (epsilon) se suma para evitar log(0) que causaría error
    entropy_orig = -np.sum(p_orig * np.log2(p_orig + np.finfo(float).eps))
    entropy_proc = -np.sum(p_proc * np.log2(p_proc + np.finfo(float).eps))
    
    # 4. SSIM (Structural Similarity Index)
    #    Métrica perceptual que compara luminancia, contraste y estructura
    #    Rango: [-1, 1], donde 1 = imágenes idénticas
    #    Para imágenes RGB (3 canales), especificar channel_axis=2
    if len(I_orig.shape) == 3:
        # Imagen a color: aplicar SSIM considerando los 3 canales
        ssim_val = ssim(I_orig, I_proc, data_range=1.0, channel_axis=2)
    else:
        # Imagen en escala de grises: SSIM estándar
        ssim_val = ssim(I_orig, I_proc, data_range=1.0)
    
    # 5. SNR (Signal-to-Noise Ratio)
    #    Relación entre la potencia de la señal procesada y la referencia
    #    Fórmula: SNR = 10 * log10(P_señal / P_referencia)
    #    Valores positivos indican mejora, negativos indican degradación
    signal_power = np.sum(I_proc ** 2)  # Potencia de la señal procesada
    ref_power = np.sum(I_orig ** 2)      # Potencia de la señal original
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
        'snr': snr_val,  # en dB
        'difference': {
            'range': range_proc - range_orig,
            'std': std_proc - std_orig,
            'entropy': entropy_proc - entropy_orig
        }
    }
    
    return metrics


def aplicar_correccion_gamma_normalizada(imagen_path, gamma=0.3, mostrar=True, output_dir=None, 
                                         c=1.0, canal_separado=True, clip_output=True):
    """
    Aplica corrección gamma con normalización [0,1] y procesamiento mejorado
    
    MÉTODO RECOMENDADO para procesamiento de imagen con gamma correction.
    Este método normaliza primero los valores de píxeles al rango [0,1],
    luego aplica la transformación gamma, preservando mejor los detalles.
    
    Transformación aplicada: I_out = c * (I_in)^gamma
    - gamma < 1: expande regiones oscuras (aclara imagen)
    - gamma = 1: sin cambios
    - gamma > 1: comprime regiones oscuras (oscurece imagen)
    
    MEJORAS IMPLEMENTADAS:
    - Validación de parámetros de entrada
    - Procesamiento por canal RGB independiente (opcional)
    - Clipping de valores fuera de rango [0,1]
    - Manejo robusto de errores
    - Factor de escala configurable
    
    Parámetros:
    -----------
    imagen_path : str
        Ruta completa o relativa del archivo de imagen
    gamma : float, default=0.3
        Exponente de la transformación gamma (debe ser > 0)
        - gamma < 1: aclara imagen
        - gamma > 1: oscurece imagen
    mostrar : bool, default=True
        Si True, genera y muestra gráficas comparativas
    output_dir : str, opcional
        Directorio donde guardar resultados. Si None, se crea automáticamente
    c : float, default=1.0
        Factor de escala/amplificación (normalmente 1.0)
    canal_separado : bool, default=True
        Si True, procesa cada canal RGB independientemente para mejor calidad
    clip_output : bool, default=True
        Si True, recorta valores fuera de [0,1] para evitar saturación
    
    Retorna:
    --------
    tuple : (I, I_gamma, metrics)
        - I: imagen original normalizada [0,1]
        - I_gamma: imagen con corrección gamma [0,1]
        - metrics: diccionario con métricas de calidad
    
    Raises:
    -------
    ValueError : Si gamma <= 0 o c <= 0
    FileNotFoundError : Si la imagen no existe
    """
    
    # ========== VALIDACIONES DE ENTRADA ==========
    if gamma <= 0:
        raise ValueError(f"El parámetro gamma debe ser > 0, se recibió: {gamma}")
    
    if c <= 0:
        raise ValueError(f"El factor de escala c debe ser > 0, se recibió: {c}")
    
    if not os.path.exists(imagen_path):
        raise FileNotFoundError(f"No se encontró la imagen: {imagen_path}")
    
    # Crear directorio de salida para guardar todos los resultados
    # Si no se especifica output_dir, crear uno basado en el nombre de la imagen
    if output_dir is None:
        imagen_nombre = os.path.splitext(os.path.basename(imagen_path))[0]
        output_dir = f"resultados_{imagen_nombre}"
    
    # exist_ok=True evita error si el directorio ya existe (sobreescritura)
    os.makedirs(output_dir, exist_ok=True)
    
    try:
        # PASO 1: Leer imagen desde archivo
        # io.imread retorna array numpy con valores uint8 [0,255]
        I = io.imread(imagen_path)
        
        # Detectar tipo de imagen
        is_color = len(I.shape) == 3 and I.shape[2] == 3
        print(f"Dimensiones: {I.shape} - {'Color (RGB)' if is_color else 'Escala de grises'}")
        
        # Verificar el rango de valores original (debería ser [0, 255] para uint8)
        rango_original = [np.min(I), np.max(I)]
        print(f"Rango original (uint8): {rango_original}")
        
    except Exception as e:
        raise IOError(f"Error al leer la imagen: {str(e)}")
    
    # PASO 2: Normalizar píxeles al rango [0,1]
    # Esto permite aplicar la corrección gamma de forma matemáticamente correcta
    # ya que la fórmula gamma asume valores entre 0 y 1
    I = I.astype(np.float64) / 255.0
    rango_normalizado = [np.min(I), np.max(I)]
    print(f"Rango normalizado: {rango_normalizado}")
    
    # PASO 3: Aplicar corrección gamma
    # Fórmula: s = c * r^gamma
    # donde: s = salida, r = entrada, c = constante de escala, gamma = exponente
    
    if is_color and canal_separado:
        # PROCESAMIENTO POR CANAL: Aplicar gamma independientemente a R, G, B
        # Esto preserva mejor el balance de color y evita desviaciones cromáticas
        print(f"\nAplicando gamma={gamma} por canal RGB independiente...")
        I_gamma = np.zeros_like(I)
        
        for canal in range(3):
            canal_nombre = ['Rojo', 'Verde', 'Azul'][canal]
            I_gamma[:, :, canal] = c * (I[:, :, canal] ** gamma)
            print(f"  Canal {canal_nombre}: rango [{np.min(I_gamma[:, :, canal]):.4f}, {np.max(I_gamma[:, :, canal]):.4f}]")
    else:
        # PROCESAMIENTO GLOBAL: Aplicar gamma a todos los canales simultáneamente
        print(f"\nAplicando gamma={gamma} de forma global...")
        I_gamma = c * (I ** gamma)
    
    # PASO 4: Aplicar clipping si está habilitado
    # Esto evita valores fuera de [0,1] que causarían problemas al guardar
    if clip_output:
        valores_fuera_rango = np.sum((I_gamma < 0) | (I_gamma > 1))
        if valores_fuera_rango > 0:
            print(f"⚠ Advertencia: {valores_fuera_rango} píxeles fuera de rango [0,1] - aplicando clipping")
            I_gamma = np.clip(I_gamma, 0, 1)
    
    # PASO 5: Calcular métricas de calidad comparando original vs procesada
    metrics = compare_intensity_metrics(I, I_gamma)
    
    # Mostrar métricas en consola para verificación inmediata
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
    
    # PASO 6: Guardar imagen procesada
    # Convertir de vuelta a rango [0,255] y tipo uint8 para guardar como imagen
    imagen_gamma_path = os.path.join(output_dir, f'imagen_gamma_{gamma}_normalizada.png')
    io.imsave(imagen_gamma_path, (I_gamma * 255).astype(np.uint8))
    print(f"\nImagen procesada guardada: {imagen_gamma_path}")
    
    # PASO 7: Guardar métricas en archivo de texto para documentación permanente
    # encoding='utf-8' asegura compatibilidad con caracteres especiales (γ, Δ)
    metrics_path = os.path.join(output_dir, 'metricas_normalizada.txt')
    with open(metrics_path, 'w', encoding='utf-8') as f:
        # Escribir encabezado con información del procesamiento
        f.write(f"Corrección Gamma (γ = {gamma}) - Método Normalizado\n")
        f.write("=" * 60 + "\n")
        f.write(f"Archivo: {os.path.basename(imagen_path)}\n")
        f.write(f"Dimensiones: {I.shape}\n")
        f.write(f"Factor de escala (c): {c}\n")
        f.write(f"Procesamiento por canal: {'Sí' if canal_separado and is_color else 'No'}\n")
        f.write(f"Clipping aplicado: {'Sí' if clip_output else 'No'}\n")
        f.write("\n")
        
        # Métricas de la imagen original
        f.write("IMAGEN ORIGINAL:\n")
        f.write(f"  Rango dinámico: {metrics['original']['range']:.4f}\n")
        f.write(f"  Desviación estándar: {metrics['original']['std']:.4f}\n")
        f.write(f"  Entropía: {metrics['original']['entropy']:.4f}\n\n")
        
        # Métricas de la imagen procesada
        f.write("IMAGEN PROCESADA:\n")
        f.write(f"  Rango dinámico: {metrics['processed']['range']:.4f}\n")
        f.write(f"  Desviación estándar: {metrics['processed']['std']:.4f}\n")
        f.write(f"  Entropía: {metrics['processed']['entropy']:.4f}\n\n")
        
        # Métricas de similitud y calidad
        f.write("MÉTRICAS DE CALIDAD:\n")
        f.write(f"  SSIM: {metrics['ssim']:.4f} (1.0 = idénticas)\n")
        f.write(f"  SNR: {metrics['snr']:.4f} dB\n\n")
        
        # Diferencias (cambios causados por la corrección gamma)
        f.write("DIFERENCIAS (Procesada - Original):\n")
        f.write(f"  Δ Rango: {metrics['difference']['range']:+.4f}\n")
        f.write(f"  Δ Desviación estándar: {metrics['difference']['std']:+.4f}\n")
        f.write(f"  Δ Entropía: {metrics['difference']['entropy']:+.4f}\n\n")
        
        # Interpretación de resultados
        f.write("INTERPRETACIÓN:\n")
        if gamma < 1:
            f.write(f"  Gamma={gamma} < 1: Expande regiones oscuras (aclara)\n")
        elif gamma > 1:
            f.write(f"  Gamma={gamma} > 1: Comprime regiones oscuras (oscurece)\n")
        else:
            f.write(f"  Gamma={gamma} = 1: Sin cambios\n")
        
        if metrics['processed']['entropy'] > metrics['original']['entropy']:
            f.write("  Mayor entropía: Imagen más detallada/compleja\n")
        else:
            f.write("  Menor entropía: Imagen más uniforme/simple\n")
    
    print(f"Métricas guardadas: {metrics_path}")
    
    # PASO 8: Generar visualización comparativa (si mostrar=True)
    if mostrar:
        # Calcular histogramas para visualizar distribución de intensidades
        # 512 bins para mayor resolución visual que el cálculo de entropía
        nbins = 512
        x = np.linspace(0, 1, nbins)  # Eje X para graficar [0, 1]
        
        # Generar histogramas de ambas imágenes
        h_I, _ = np.histogram(I.ravel(), bins=nbins, range=(0, 1))
        h_gamma, _ = np.histogram(I_gamma.ravel(), bins=nbins, range=(0, 1))
        
        # Normalizar histogramas para obtener densidades de probabilidad
        # Esto facilita la comparación entre imágenes de diferentes tamaños
        h_I = h_I / I.size
        h_gamma = h_gamma / I_gamma.size
        
        # Visualización
        fig = plt.figure(figsize=(12, 8))
        
        plt.subplot(2, 2, 1)
        plt.imshow(I, cmap='gray' if len(I.shape) == 2 else None)
        plt.title('Intensidades atenuadas')
        plt.axis('off')
        
        plt.subplot(2, 2, 2)
        plt.imshow(I_gamma, cmap='gray' if len(I_gamma.shape) == 2 else None)
        plt.title(f'Corrección gamma (γ = {gamma})')
        plt.axis('off')
        
        plt.subplot(2, 2, 3)
        plt.plot(x, h_I, 'b')
        plt.title('Histograma atenuado')
        plt.xlim([0, 1])
        plt.grid(True)
        
        plt.subplot(2, 2, 4)
        plt.plot(x, h_gamma, 'r')
        plt.title('Histograma con gamma')
        plt.xlim([0, 1])
        plt.grid(True)
        
        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, 'visualizacion_normalizada.png'), dpi=150, bbox_inches='tight')
        print(f"Gráfica guardada: {os.path.join(output_dir, 'visualizacion_normalizada.png')}")
        plt.show()
    
    return I, I_gamma, metrics


def aplicar_correccion_gamma_sin_normalizar(imagen_path, gamma=0.3, mostrar=True, output_dir=None):
    """
    Aplica corrección gamma sin normalización inicial (rango [0,255])
    
    MÉTODO ALTERNATIVO que trabaja directamente con valores [0,255].
    A diferencia del método normalizado, este aplica gamma sobre valores enteros
    y luego reescala el resultado. Puede producir resultados diferentes debido
    a la aritmética en diferentes rangos numéricos.
    
    Secuencia: I[0,255] -> I^gamma -> Reescalar[0,255] -> uint8
    
    Parámetros:
    -----------
    imagen_path : str
        Ruta completa o relativa del archivo de imagen
    gamma : float, default=0.3
        Exponente de la transformación gamma (<1 aclara, >1 oscurece)
    mostrar : bool, default=True
        Si True, genera y muestra gráficas comparativas
    output_dir : str, opcional
        Directorio donde guardar resultados. Si None, se crea automáticamente
    
    Retorna:
    --------
    tuple : (I_uint8, I_gamma_uint8)
        - I_uint8: imagen original en formato uint8 [0,255]
        - I_gamma_uint8: imagen procesada en formato uint8 [0,255]
    """
    
    # Crear directorio de salida si no existe
    if output_dir is None:
        imagen_nombre = os.path.splitext(os.path.basename(imagen_path))[0]
        output_dir = f"resultados_{imagen_nombre}"
    
    os.makedirs(output_dir, exist_ok=True)
    
    # PASO 1: Leer imagen y convertir a float64 SIN normalizar a [0,1]
    # Los valores quedan en rango [0,255] pero en punto flotante
    I = io.imread(imagen_path).astype(np.float64)
    
    # PASO 2: Definir parámetro de escala
    c = 1  # Factor de escala (sin amplificación)
    
    # PASO 3: Aplicar corrección gamma directamente sobre valores [0,255]
    # NOTA: Esto puede producir valores muy grandes (ej: 255^0.3 ≈ 6.3)
    I_gamma = c * (I ** gamma)
    
    # PASO 4: Reescalar el resultado al rango [0, 255]
    # Usamos normalización min-max: (x - min) / (max - min) * 255
    # Esto asegura que el resultado use todo el rango dinámico disponible
    I_gamma_scaled = (I_gamma - np.min(I_gamma)) / (np.max(I_gamma) - np.min(I_gamma)) * 255
    
    # PASO 5: Convertir ambas imágenes a uint8 para guardar/visualizar
    I_gamma_uint8 = I_gamma_scaled.astype(np.uint8)
    I_uint8 = I.astype(np.uint8)
    
    # Guardar imagen procesada
    imagen_gamma_path = os.path.join(output_dir, f'imagen_gamma_{gamma}_sin_normalizar.png')
    io.imsave(imagen_gamma_path, I_gamma_uint8)
    print(f"Imagen procesada guardada: {imagen_gamma_path}")
    
    if mostrar:
        # Calcular histogramas normalizados
        nbins = 512
        x = np.linspace(0, 255, nbins)
        
        h_I, _ = np.histogram(I_uint8.ravel(), bins=nbins, range=(0, 255))
        h_gamma, _ = np.histogram(I_gamma_uint8.ravel(), bins=nbins, range=(0, 255))
        
        # Normalizar
        h_I = h_I / I_uint8.size
        h_gamma = h_gamma / I_gamma_uint8.size
        
        # Visualización
        fig = plt.figure(figsize=(12, 8))
        
        plt.subplot(2, 2, 1)
        plt.imshow(I_uint8, cmap='gray' if len(I_uint8.shape) == 2 else None)
        plt.title('Imagen atenuada')
        plt.axis('off')
        
        plt.subplot(2, 2, 2)
        plt.imshow(I_gamma_uint8, cmap='gray' if len(I_gamma_uint8.shape) == 2 else None)
        plt.title(f'Gamma corregida (γ = {gamma})')
        plt.axis('off')
        
        plt.subplot(2, 2, 3)
        plt.plot(x, h_I, 'b')
        plt.title('Histograma atenuado')
        plt.xlim([0, 255])
        plt.grid(True)
        
        plt.subplot(2, 2, 4)
        plt.plot(x, h_gamma, 'r')
        plt.title('Histograma gamma')
        plt.xlim([0, 255])
        plt.grid(True)
        
        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, 'visualizacion_sin_normalizar.png'), dpi=150, bbox_inches='tight')
        print(f"Gráfica guardada: {os.path.join(output_dir, 'visualizacion_sin_normalizar.png')}")
        plt.show()
    
    return I_uint8, I_gamma_uint8


# ============================================================================
# BLOQUE PRINCIPAL DE EJECUCIÓN
# ============================================================================
# Este bloque se ejecuta solo cuando el script se corre directamente
# (no cuando se importa como módulo)
if __name__ == "__main__":
    # Importar módulo para búsqueda de archivos con patrones
    import glob
    
    # Configuración de directorios
    imagenes_dir = 'imagenes_seleccionadas'  # Carpeta con imágenes de entrada
    
    # Crear carpeta principal de salida con NOMBRE FIJO (no timestamp)
    # exist_ok=True permite sobrescribir resultados anteriores
    carpeta_principal = "correcciones_gamma"
    os.makedirs(carpeta_principal, exist_ok=True)
    
    print("=" * 70)
    print(f"CARPETA PRINCIPAL DE RESULTADOS: {carpeta_principal}")
    print("=" * 70 + "\n")
    
    # Verificar que existe el directorio de entrada
    if os.path.exists(imagenes_dir):
        # Buscar todas las imágenes en formatos comunes (PNG, JPG, JPEG)
        # glob.glob retorna lista de rutas que coinciden con el patrón
        imagenes = glob.glob(os.path.join(imagenes_dir, '*.png')) + \
                   glob.glob(os.path.join(imagenes_dir, '*.jpg')) + \
                   glob.glob(os.path.join(imagenes_dir, '*.jpeg'))
        
        if imagenes:
            print(f"Encontradas {len(imagenes)} imágenes para procesar\n")
            
            # Iterar sobre cada imagen encontrada
            # enumerate(imagenes, 1) proporciona índice comenzando en 1
            for idx, imagen_path in enumerate(imagenes, 1):
                # Extraer nombre de la imagen sin extensión para crear carpeta
                imagen_nombre = os.path.splitext(os.path.basename(imagen_path))[0]
                # Crear subcarpeta específica para esta imagen
                output_dir = os.path.join(carpeta_principal, imagen_nombre)
                
                # Mostrar progreso en consola
                print("=" * 70)
                print(f"[{idx}/{len(imagenes)}] Procesando: {os.path.basename(imagen_path)}")
                print(f"Carpeta de salida: {output_dir}")
                print("=" * 70)
                
                # MÉTODO 1: Corrección gamma con normalización [0,1]
                # Este es el método matemáticamente correcto y recomendado
                print("\nMÉTODO 1: Corrección gamma con normalización [0,1]")
                print("-" * 70)
                I, I_gamma, metrics = aplicar_correccion_gamma_normalizada(
                    imagen_path, gamma=0.3, mostrar=False, output_dir=output_dir
                )
                
                # MÉTODO 2: Corrección gamma sin normalización previa
                # Método alternativo que trabaja directamente con [0,255]
                print("\nMÉTODO 2: Corrección gamma sin normalización inicial")
                print("-" * 70)
                I_uint8, I_gamma_uint8 = aplicar_correccion_gamma_sin_normalizar(
                    imagen_path, gamma=0.3, mostrar=False, output_dir=output_dir
                )
                
                # Confirmar procesamiento exitoso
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
