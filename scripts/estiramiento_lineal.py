"""
Estiramiento de Contraste (Contrast Stretching)
================================================

Este script implementa la técnica de estiramiento de contraste lineal,
que expande el rango dinámico de una imagen para mejorar su contraste.

Autor: Convertido de MATLAB a Python
Fecha: 2025
"""

import numpy as np
import matplotlib.pyplot as plt
from PIL import Image
from skimage.metrics import structural_similarity as ssim
from skimage import exposure
import os
import glob


def compare_intensity_metrics(original, processed, nombre_metodo):
    """
    Compara métricas de intensidad entre imagen original y procesada.
    
    Parámetros:
    -----------
    original : ndarray
        Imagen original en escala de grises [0,1]
    processed : ndarray
        Imagen procesada en escala de grises [0,1]
    nombre_metodo : str
        Nombre del método de procesamiento
    
    Retorna:
    --------
    dict : Diccionario con las métricas calculadas
    """
    # Calcular SSIM (Structural Similarity Index)
    # Mide la similitud estructural entre las dos imágenes
    # Usar win_size adaptativo para imágenes pequeñas
    min_dim = min(original.shape[0], original.shape[1])
    
    # Si la imagen es muy pequeña, usar ventana mínima
    if min_dim < 7:
        win_size = 3 if min_dim >= 3 else None
    else:
        win_size = min(7, min_dim if min_dim % 2 == 1 else min_dim - 1)
        win_size = max(3, win_size)
    
    # Calcular SSIM solo si la imagen es lo suficientemente grande
    if win_size is not None and min_dim >= 3:
        ssim_value = ssim(original, processed, data_range=1.0, win_size=win_size)
    else:
        ssim_value = 1.0  # Imagen demasiado pequeña, asumir perfecta similaridad
    
    # Calcular SNR (Signal-to-Noise Ratio)
    # Mide la relación entre la señal útil y el ruido
    signal_power = np.sum(processed ** 2)
    noise_power = np.sum((processed - original) ** 2)
    if noise_power > 0:
        snr_value = 10 * np.log10(signal_power / noise_power)
    else:
        snr_value = float('inf')
    
    # Calcular entropía (medida de información en la imagen)
    # Mayor entropía = más información\/detalles en la imagen
    hist_orig, _ = np.histogram(original, bins=256, range=(0, 1))
    hist_proc, _ = np.histogram(processed, bins=256, range=(0, 1))
    
    def calculate_entropy(hist):
        hist = hist[hist > 0]  # Eliminar bins vacíos
        prob = hist / hist.sum()
        return -np.sum(prob * np.log2(prob))
    
    entropy_orig = calculate_entropy(hist_orig)
    entropy_proc = calculate_entropy(hist_proc)
    
    # Calcular rango dinámico
    dynamic_range_orig = (original.min(), original.max())
    dynamic_range_proc = (processed.min(), processed.max())
    
    # Calcular desviación estándar (medida de contraste)
    std_orig = np.std(original)
    std_proc = np.std(processed)
    
    metrics = {
        'ssim': ssim_value,
        'snr': snr_value,
        'entropy_original': entropy_orig,
        'entropy_processed': entropy_proc,
        'std_original': std_orig,
        'std_processed': std_proc,
        'range_original': dynamic_range_orig,
        'range_processed': dynamic_range_proc
    }
    
    return metrics


def aplicar_estiramiento_lineal():
    """
    Aplica estiramiento de contraste lineal a todas las imágenes en la carpeta
    imagenes_seleccionadas/.
    
    El estiramiento lineal mapea el rango [min, max] de la imagen al rango [0, 1]
    completo, mejorando el contraste de imágenes oscuras o de bajo contraste.
    
    Fórmula: s = (r - r_min) / (r_max - r_min)
    donde:
        r = intensidad original
        s = intensidad estirada
        r_min, r_max = mínimo y máximo de la imagen original
    """
    # Crear carpeta de salida si no existe
    output_folder = "estiramiento_lineal"
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
        print(f"Carpeta creada: {output_folder}/")
    
    # Obtener todas las imágenes PNG de la carpeta imagenes_seleccionadas
    input_folder = "imagenes_seleccionadas"
    image_files = glob.glob(os.path.join(input_folder, "*.png"))
    
    # Filtrar visualizaciones y archivos muy pequeños
    image_files = [f for f in image_files if 'visualizacion' not in os.path.basename(f).lower()]
    
    if not image_files:
        print(f"No se encontraron imágenes PNG en {input_folder}/")
        return
    
    print(f"\nProcesando {len(image_files)} imágenes con estiramiento lineal...\n")
    
    for image_path in image_files:
        # Obtener nombre base del archivo sin extensión
        base_name = os.path.splitext(os.path.basename(image_path))[0]
        
        # Crear subcarpeta para esta imagen
        image_output_folder = os.path.join(output_folder, base_name)
        if not os.path.exists(image_output_folder):
            os.makedirs(image_output_folder)
        
        # Cargar imagen y convertir a escala de grises [0,1]
        img = Image.open(image_path)
        
        # Validar tamaño mínimo de imagen
        if img.size[0] < 7 or img.size[1] < 7:
            print(f"⚠️  Saltando {base_name}: imagen muy pequeña ({img.size[0]}x{img.size[1]})")
            continue
        
        # Convertir RGB a escala de grises usando pesos ITU-R BT.601
        # Y = 0.299*R + 0.587*G + 0.114*B
        if img.mode == 'RGB':
            img_array = np.array(img).astype(np.float64) / 255.0
            img_gray = 0.299 * img_array[:,:,0] + 0.587 * img_array[:,:,1] + 0.114 * img_array[:,:,2]
        else:
            img_gray = np.array(img).astype(np.float64) / 255.0
        
        # Simular una imagen con niveles de intensidad atenuados
        # Multiplicar por 0.3 comprime el histograma hacia la zona oscura
        # El píxel más brillante (1.0) ahora es 0.3
        img_low = img_gray * 0.3
        
        # Aplicar estiramiento lineal (normalización)
        # Paso 1: Encontrar el valor mínimo y máximo de la imagen atenuada
        I_min = np.min(img_low)
        I_max = np.max(img_low)
        
        # Paso 2: Aplicar la fórmula de normalización
        # Restar I_min desplaza el histograma para que empiece en 0
        # Dividir por (I_max - I_min) escala el histograma para que termine en 1
        # Esto es equivalente a la función mat2gray de MATLAB
        img_stretched = (img_low - I_min) / (I_max - I_min)
        
        # Calcular métricas comparativas
        metrics = compare_intensity_metrics(img_gray, img_stretched, "Estiramiento Lineal")
        
        # Guardar imagen procesada
        output_image_path = os.path.join(image_output_folder, "imagen_estirada.png")
        img_stretched_uint8 = (img_stretched * 255).astype(np.uint8)
        Image.fromarray(img_stretched_uint8).save(output_image_path)
        
        # Guardar métricas en archivo de texto
        metrics_path = os.path.join(image_output_folder, "metricas_estiramiento.txt")
        with open(metrics_path, 'w', encoding='utf-8') as f:
            f.write("=" * 60 + "\n")
            f.write(f"MÉTRICAS DE ESTIRAMIENTO LINEAL - {base_name}\n")
            f.write("=" * 60 + "\n\n")
            
            f.write("ESTIRAMIENTO DE CONTRASTE LINEAL:\n")
            f.write("-" * 60 + "\n")
            f.write("Mapea el rango [min, max] al rango completo [0, 1]\n")
            f.write("Fórmula: s = (r - r_min) / (r_max - r_min)\n\n")
            
            f.write("COMPARACIÓN DE MÉTRICAS:\n")
            f.write("-" * 60 + "\n")
            f.write(f"SSIM (similitud estructural): {metrics['ssim']:.4f}\n")
            f.write("  → Valor cercano a 1 indica alta similitud con la original\n\n")
            
            f.write(f"SNR (relación señal-ruido): {metrics['snr']:.2f} dB\n")
            if metrics['snr'] > 20:
                f.write("  → SNR alto: buena calidad de procesamiento\n\n")
            elif metrics['snr'] > 10:
                f.write("  → SNR medio: calidad aceptable\n\n")
            else:
                f.write("  → SNR bajo: posible degradación\n\n")
            
            f.write(f"Entropía original: {metrics['entropy_original']:.4f}\n")
            f.write(f"Entropía procesada: {metrics['entropy_processed']:.4f}\n")
            cambio_entropia = ((metrics['entropy_processed'] - metrics['entropy_original']) / 
                             metrics['entropy_original'] * 100)
            f.write(f"  → Cambio: {cambio_entropia:+.2f}%\n\n")
            
            f.write(f"Desviación estándar original: {metrics['std_original']:.4f}\n")
            f.write(f"Desviación estándar procesada: {metrics['std_processed']:.4f}\n")
            cambio_std = ((metrics['std_processed'] - metrics['std_original']) / 
                         metrics['std_original'] * 100)
            f.write(f"  → Cambio: {cambio_std:+.2f}% (mayor std = mejor contraste)\n\n")
            
            f.write(f"Rango dinámico original: [{metrics['range_original'][0]:.4f}, "
                   f"{metrics['range_original'][1]:.4f}]\n")
            f.write(f"Rango dinámico procesado: [{metrics['range_processed'][0]:.4f}, "
                   f"{metrics['range_processed'][1]:.4f}]\n\n")
            
            f.write("INTERPRETACIÓN:\n")
            f.write("-" * 60 + "\n")
            f.write("El estiramiento lineal expande el rango de intensidades\n")
            f.write("comprimido [0, 0.3] al rango completo [0, 1], mejorando\n")
            f.write("significativamente el contraste de la imagen.\n\n")
            f.write("El histograma estirado se distribuye uniformemente en todo\n")
            f.write("el rango disponible, haciendo más visibles los detalles.\n")
        
        # Crear visualización comparativa
        fig = plt.figure(figsize=(16, 10))
        
        # Gráfica 1: Función de estiramiento de contraste
        ax1 = plt.subplot(2, 3, 1)
        # Crear vector de intensidades comprimidas [0, 0.3]
        r = np.linspace(0, 0.3, 100)
        # Aplicar estiramiento lineal
        s = (r - 0.0) / (0.3 - 0.0)
        ax1.plot(r, s, 'b-', linewidth=2)
        ax1.set_xlabel('Intensidad Original (r) - Comprimida', fontsize=10)
        ax1.set_ylabel('Intensidad Estirada (s)', fontsize=10)
        ax1.set_title('Función de Estiramiento Lineal', fontsize=12, fontweight='bold')
        ax1.set_xlim([0, 0.3])
        ax1.set_ylim([0, 1])
        ax1.grid(True, alpha=0.3)
        
        # Gráfica 2: Imagen original
        ax2 = plt.subplot(2, 3, 2)
        im2 = ax2.imshow(img_gray, cmap='gray', vmin=0, vmax=1)
        ax2.set_title(f'Imagen Original\nRango: [{metrics["range_original"][0]:.2f}, '
                     f'{metrics["range_original"][1]:.2f}]', fontsize=10, fontweight='bold')
        ax2.axis('off')
        plt.colorbar(im2, ax=ax2, fraction=0.046, pad=0.04)
        
        # Gráfica 3: Imagen atenuada
        ax3 = plt.subplot(2, 3, 3)
        im3 = ax3.imshow(img_low, cmap='gray', vmin=0, vmax=1)
        ax3.set_title(f'Imagen Atenuada (×0.3)\nRango: [{I_min:.2f}, {I_max:.2f}]', 
                     fontsize=10, fontweight='bold')
        ax3.axis('off')
        plt.colorbar(im3, ax=ax3, fraction=0.046, pad=0.04)
        
        # Gráfica 4: Imagen estirada
        ax4 = plt.subplot(2, 3, 4)
        im4 = ax4.imshow(img_stretched, cmap='gray', vmin=0, vmax=1)
        ax4.set_title(f'Imagen Estirada\nRango: [{metrics["range_processed"][0]:.2f}, '
                     f'{metrics["range_processed"][1]:.2f}]', fontsize=10, fontweight='bold')
        ax4.axis('off')
        plt.colorbar(im4, ax=ax4, fraction=0.046, pad=0.04)
        
        # Gráfica 5: Histogramas comparativos
        ax5 = plt.subplot(2, 3, 5)
        x = np.linspace(0, 1, 512)
        hist_orig, bins_orig = np.histogram(img_gray, bins=512, range=(0, 1))
        hist_low, bins_low = np.histogram(img_low, bins=512, range=(0, 1))
        hist_stretched, bins_stretched = np.histogram(img_stretched, bins=512, range=(0, 1))
        
        # Normalizar histogramas
        hist_orig = hist_orig / img_gray.size
        hist_low = hist_low / img_low.size
        hist_stretched = hist_stretched / img_stretched.size
        
        ax5.plot(x, hist_orig, 'k-', label='Original', linewidth=1.5, alpha=0.7)
        ax5.plot(x, hist_low, 'b-', label='Atenuada', linewidth=1.5, alpha=0.7)
        ax5.plot(x, hist_stretched, 'r-', label='Estirada', linewidth=1.5, alpha=0.7)
        ax5.set_xlabel('Intensidad', fontsize=10)
        ax5.set_ylabel('Frecuencia Normalizada', fontsize=10)
        ax5.set_title('Comparación de Histogramas', fontsize=12, fontweight='bold')
        ax5.set_xlim([0, 1])
        ax5.legend(loc='upper right')
        ax5.grid(True, alpha=0.3)
        
        # Gráfica 6: Métricas de calidad
        ax6 = plt.subplot(2, 3, 6)
        ax6.axis('off')
        
        metrics_text = f"""
        MÉTRICAS DE CALIDAD
        {'='*30}
        
        SSIM: {metrics['ssim']:.4f}
        SNR: {metrics['snr']:.2f} dB
        
        Entropía:
          Original: {metrics['entropy_original']:.4f}
          Procesada: {metrics['entropy_processed']:.4f}
          Cambio: {cambio_entropia:+.2f}%
        
        Desviación estándar:
          Original: {metrics['std_original']:.4f}
          Procesada: {metrics['std_processed']:.4f}
          Cambio: {cambio_std:+.2f}%
        
        Rango dinámico:
          Original: [{metrics['range_original'][0]:.2f}, {metrics['range_original'][1]:.2f}]
          Procesado: [{metrics['range_processed'][0]:.2f}, {metrics['range_processed'][1]:.2f}]
        """
        
        ax6.text(0.1, 0.5, metrics_text, fontsize=9, family='monospace',
                verticalalignment='center')
        
        plt.suptitle(f'Estiramiento Lineal - {base_name}', fontsize=14, fontweight='bold', y=0.98)
        plt.tight_layout(rect=[0, 0, 1, 0.97])
        
        # Guardar visualización
        visualization_path = os.path.join(image_output_folder, "visualizacion_estiramiento.png")
        plt.savefig(visualization_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        # Mostrar progreso
        print(f"[OK] {base_name}:")
        print(f"  - Rango original: [{metrics['range_original'][0]:.4f}, {metrics['range_original'][1]:.4f}]")
        print(f"  - Rango atenuado: [{I_min:.4f}, {I_max:.4f}]")
        print(f"  - Rango estirado: [{metrics['range_processed'][0]:.4f}, {metrics['range_processed'][1]:.4f}]")
        print(f"  - SSIM: {metrics['ssim']:.4f}, SNR: {metrics['snr']:.2f} dB")
        print(f"  - Std: {metrics['std_original']:.4f} -> {metrics['std_processed']:.4f} ({cambio_std:+.2f}%)")
        print()
    
    print(f"\n{'='*60}")
    print(f"Procesamiento completado!")
    print(f"Resultados guardados en: {output_folder}/")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    aplicar_estiramiento_lineal()
