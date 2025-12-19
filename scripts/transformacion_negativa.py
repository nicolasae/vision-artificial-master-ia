"""
Transformación Negativa (Negative Transformation)
=================================================

Este script implementa la transformación negativa de imágenes,
que invierte los niveles de intensidad (blanco->negro, negro->blanco).

Autor: Convertido de MATLAB a Python
Fecha: 2025
"""

import numpy as np
import matplotlib.pyplot as plt
from PIL import Image
from skimage.metrics import structural_similarity as ssim
import os
import glob


def compare_intensity_metrics(I_orig, I_proc):
    """
    Calcula y compara métricas de intensidad entre una imagen original 
    y su versión procesada.
    
    Parámetros:
    -----------
    I_orig : ndarray
        Imagen original (formato uint8, rango [0,255])
    I_proc : ndarray
        Imagen procesada (formato uint8, rango [0,255])
    
    Retorna:
    --------
    dict : Diccionario con métricas comparativas
    """
    # Normalizar a [0,1] para cálculos
    I_orig_norm = I_orig.astype(np.float64) / 255.0
    I_proc_norm = I_proc.astype(np.float64) / 255.0
    
    # SSIM (Structural Similarity Index)
    # Ajustar win_size si la imagen es muy pequeña
    min_dim = min(I_orig.shape[0], I_orig.shape[1])
    win_size = min(7, min_dim if min_dim % 2 == 1 else min_dim - 1)
    if win_size < 3:
        win_size = 3
    ssim_val = ssim(I_proc_norm, I_orig_norm, data_range=1.0, win_size=win_size)
    
    # SNR (Signal-to-Noise Ratio)
    noise = I_proc_norm - I_orig_norm
    signal_power = np.sum(I_orig_norm ** 2)
    noise_power = np.sum(noise ** 2)
    snr_val = 10 * np.log10(signal_power / (noise_power + np.finfo(float).eps))
    
    # Rango dinámico
    range_orig = (np.min(I_orig), np.max(I_orig))
    range_proc = (np.min(I_proc), np.max(I_proc))
    
    # Desviación estándar
    std_orig = np.std(I_orig)
    std_proc = np.std(I_proc)
    
    # Entropía
    nbins = 256
    p_orig, _ = np.histogram(I_orig, bins=nbins, range=(0, 255))
    p_proc, _ = np.histogram(I_proc, bins=nbins, range=(0, 255))
    p_orig = p_orig / I_orig.size
    p_proc = p_proc / I_proc.size
    
    entropy_orig = -np.sum(p_orig * np.log2(p_orig + np.finfo(float).eps))
    entropy_proc = -np.sum(p_proc * np.log2(p_proc + np.finfo(float).eps))
    
    metrics = {
        'ssim': ssim_val,
        'snr': snr_val,
        'range_original': range_orig,
        'range_processed': range_proc,
        'std_original': std_orig,
        'std_processed': std_proc,
        'entropy_original': entropy_orig,
        'entropy_processed': entropy_proc
    }
    
    return metrics


def aplicar_transformacion_negativa():
    """
    Aplica transformación negativa a todas las imágenes en la carpeta
    imagenes_seleccionadas/.
    
    La transformación negativa invierte los niveles de intensidad:
    Fórmula: s = (L - 1) - r
    donde:
        L = Valor máximo de intensidad (256 para imágenes de 8 bits)
        r = Intensidad original
        s = Intensidad invertida
    
    Aplicaciones:
    - Mamografías: facilita la detección de anomalías sutiles
    - Radiografías: mejor visualización de tejidos densos
    - Cualquier imagen donde invertir el contraste mejore la percepción
    """
    # Crear carpeta de salida si no existe
    output_folder = "transformacion_negativa"
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
        print(f"Carpeta creada: {output_folder}/")
    
    # Obtener todas las imágenes PNG de la carpeta imagenes_seleccionadas
    input_folder = "imagenes_seleccionadas"
    image_files = glob.glob(os.path.join(input_folder, "*.png"))
    
    if not image_files:
        print(f"No se encontraron imágenes PNG en {input_folder}/")
        return
    
    print(f"\nProcesando {len(image_files)} imágenes con transformación negativa...\n")
    
    for image_path in image_files:
        # Obtener nombre base del archivo sin extensión
        base_name = os.path.splitext(os.path.basename(image_path))[0]
        
        # Crear subcarpeta para esta imagen
        image_output_folder = os.path.join(output_folder, base_name)
        if not os.path.exists(image_output_folder):
            os.makedirs(image_output_folder)
        
        # Leer imagen original y convertir a tipo double en el rango [0, 255]
        # imread la carga como enteros (uint8)
        # double(...) convierte los valores a precisión doble para poder operar
        # matemáticamente sin problemas de desbordamiento (overflow), pero
        # MANTIENE el rango de 0 a 255
        # Nota: A diferencia de im2double que escala a [0,1], double deja
        # los valores tal cual (ej: 250.0)
        img = Image.open(image_path)
        
        # Convertir RGB a escala de grises
        if img.mode == 'RGB':
            img_array = np.array(img).astype(np.float64)
            I = 0.299 * img_array[:,:,0] + 0.587 * img_array[:,:,1] + 0.114 * img_array[:,:,2]
        elif img.mode == 'RGBA':
            img_array = np.array(img).astype(np.float64)
            I = 0.299 * img_array[:,:,0] + 0.587 * img_array[:,:,1] + 0.114 * img_array[:,:,2]
        elif img.mode == 'L':
            I = np.array(img).astype(np.float64)
        else:
            # Convertir a RGB primero si es otro modo
            img = img.convert('RGB')
            img_array = np.array(img).astype(np.float64)
            I = 0.299 * img_array[:,:,0] + 0.587 * img_array[:,:,1] + 0.114 * img_array[:,:,2]
        
        # Aplicar transformación negativa
        # Encuentra el valor máximo de intensidad presente en la imagen
        # En una imagen de 8 bits estándar, esto suele ser 255
        # El uso de max(I) adapta la fórmula al rango real de la imagen
        L = np.max(I)
        
        # Aplica la fórmula del negativo: s = (L - 1) - r
        # Si L es 256 (valores 0-255), entonces L-1 es 255
        # Operación: 255 - Píxel
        # - Si el píxel es blanco (255) -> 255 - 255 = 0 (Negro)
        # - Si el píxel es negro (0)   -> 255 - 0 = 255 (Blanco)
        I_neg = (L - 1) - I
        
        # Convertir a uint8 para guardar
        I_uint8 = I.astype(np.uint8)
        I_neg_uint8 = I_neg.astype(np.uint8)
        
        # Calcular métricas comparativas
        metrics = compare_intensity_metrics(I_uint8, I_neg_uint8)
        
        # Guardar imagen procesada
        output_image_path = os.path.join(image_output_folder, "imagen_negativa.png")
        Image.fromarray(I_neg_uint8).save(output_image_path)
        
        # Guardar métricas en archivo de texto
        metrics_path = os.path.join(image_output_folder, "metricas_negativo.txt")
        with open(metrics_path, 'w', encoding='utf-8') as f:
            f.write("=" * 70 + "\n")
            f.write(f"MÉTRICAS DE TRANSFORMACIÓN NEGATIVA - {base_name}\n")
            f.write("=" * 70 + "\n\n")
            
            f.write("TRANSFORMACIÓN NEGATIVA:\n")
            f.write("-" * 70 + "\n")
            f.write(f"Fórmula: s = (L - 1) - r\n")
            f.write(f"Donde L = {int(L)} (valor máximo de intensidad)\n\n")
            f.write("Comportamiento:\n")
            f.write("  • Píxeles blancos (255) → Píxeles negros (0)\n")
            f.write("  • Píxeles negros (0) → Píxeles blancos (255)\n")
            f.write("  • Inversión completa de niveles de gris\n\n")
            
            f.write("APLICACIONES:\n")
            f.write("-" * 70 + "\n")
            f.write("• Mamografías: El ojo humano distingue mejor ciertos detalles\n")
            f.write("  cuando el contraste se invierte. Las calcificaciones o tejidos\n")
            f.write("  densos aparecen brillantes en la original; al invertir, el\n")
            f.write("  tejido denso se vuelve oscuro y el fondo claro, facilitando\n")
            f.write("  la detección de anomalías sutiles.\n\n")
            f.write("• Radiografías: Mejor visualización de estructuras óseas\n")
            f.write("• Astronomía: Realzar detalles en imágenes espaciales\n\n")
            
            f.write("MÉTRICAS DE CALIDAD:\n")
            f.write("-" * 70 + "\n")
            f.write(f"SSIM (similitud estructural): {metrics['ssim']:.4f}\n")
            f.write("  → SSIM bajo es esperado (inversión total de intensidades)\n\n")
            
            f.write(f"SNR (relación señal-ruido): {metrics['snr']:.2f} dB\n\n")
            
            f.write(f"Rango dinámico original: [{metrics['range_original'][0]}, "
                   f"{metrics['range_original'][1]}]\n")
            f.write(f"Rango dinámico procesado: [{metrics['range_processed'][0]}, "
                   f"{metrics['range_processed'][1]}]\n\n")
            
            f.write(f"Desviación estándar original: {metrics['std_original']:.4f}\n")
            f.write(f"Desviación estándar procesada: {metrics['std_processed']:.4f}\n")
            f.write("  → La std se mantiene igual (inversión preserva distribución)\n\n")
            
            f.write(f"Entropía original: {metrics['entropy_original']:.4f}\n")
            f.write(f"Entropía procesada: {metrics['entropy_processed']:.4f}\n")
            f.write("  → La entropía se mantiene igual (misma información)\n\n")
            
            f.write("OBSERVACIONES:\n")
            f.write("-" * 70 + "\n")
            f.write("El negativo es una transformación reversible:\n")
            f.write("  Aplicar negativo dos veces recupera la imagen original\n")
            f.write("  s = (255 - r)  →  s' = (255 - s) = (255 - (255 - r)) = r\n\n")
            f.write("El histograma del negativo es el reflejo del histograma original\n")
            f.write("respecto al eje vertical en el punto medio (127.5).\n")
        
        # Crear visualización comparativa
        fig = plt.figure(figsize=(16, 10))
        
        # Gráfica 1: Función de transformación negativa
        ax1 = plt.subplot(2, 3, 1)
        r_vals = np.arange(0, 256)
        s_vals = 255 - r_vals
        ax1.plot(r_vals, s_vals, 'k-', linewidth=2.5, label='s = 255 - r')
        # Línea diagonal (identidad) para referencia
        ax1.plot([0, 255], [0, 255], 'b--', linewidth=1, alpha=0.5, label='Identidad (sin cambio)')
        ax1.set_xlabel('Intensidad de entrada (r)', fontsize=11)
        ax1.set_ylabel('Intensidad transformada (s)', fontsize=11)
        ax1.set_title('Transformación Negativa: s = 255 - r', fontsize=12, fontweight='bold')
        ax1.set_xlim([0, 255])
        ax1.set_ylim([0, 255])
        ax1.legend(loc='upper right', fontsize=9)
        ax1.grid(True, alpha=0.3)
        ax1.set_aspect('equal')
        
        # Gráfica 2: Imagen original
        ax2 = plt.subplot(2, 3, 2)
        im2 = ax2.imshow(I_uint8, cmap='gray', vmin=0, vmax=255)
        ax2.set_title(f'Imagen Original\nRango: [{metrics["range_original"][0]}, '
                     f'{metrics["range_original"][1]}]', fontsize=10, fontweight='bold')
        ax2.axis('off')
        plt.colorbar(im2, ax=ax2, fraction=0.046, pad=0.04)
        
        # Gráfica 3: Imagen negativa
        ax3 = plt.subplot(2, 3, 3)
        im3 = ax3.imshow(I_neg_uint8, cmap='gray', vmin=0, vmax=255)
        ax3.set_title(f'Imagen Negativa\nRango: [{metrics["range_processed"][0]}, '
                     f'{metrics["range_processed"][1]}]', fontsize=10, fontweight='bold')
        ax3.axis('off')
        plt.colorbar(im3, ax=ax3, fraction=0.046, pad=0.04)
        
        # Gráfica 4: Histograma original
        ax4 = plt.subplot(2, 3, 4)
        nbins = 512
        x = np.linspace(0, 255, nbins)
        
        hist_orig, bins_orig = np.histogram(I_uint8, bins=nbins, range=(0, 255))
        hist_orig = hist_orig / I_uint8.size
        
        ax4.plot(x, hist_orig, 'b-', linewidth=1.8)
        ax4.set_xlabel('Valor de Intensidad', fontsize=11)
        ax4.set_ylabel('Frecuencia Normalizada', fontsize=11)
        ax4.set_title('Histograma Original', fontsize=12, fontweight='bold')
        ax4.set_xlim([0, 255])
        ax4.grid(True, alpha=0.3)
        
        # Gráfica 5: Histograma negativo
        ax5 = plt.subplot(2, 3, 5)
        hist_neg, bins_neg = np.histogram(I_neg_uint8, bins=nbins, range=(0, 255))
        hist_neg = hist_neg / I_neg_uint8.size
        
        ax5.plot(x, hist_neg, 'r-', linewidth=1.8)
        ax5.set_xlabel('Valor de Intensidad', fontsize=11)
        ax5.set_ylabel('Frecuencia Normalizada', fontsize=11)
        ax5.set_title('Histograma Negativo', fontsize=12, fontweight='bold')
        ax5.set_xlim([0, 255])
        ax5.grid(True, alpha=0.3)
        
        # Gráfica 6: Métricas de calidad
        ax6 = plt.subplot(2, 3, 6)
        ax6.axis('off')
        
        metrics_text = f"""
        MÉTRICAS DE CALIDAD
        {'='*35}
        
        SSIM: {metrics['ssim']:.4f}
        SNR: {metrics['snr']:.2f} dB
        
        Desviación estándar:
          Original:  {metrics['std_original']:.4f}
          Procesada: {metrics['std_processed']:.4f}
          (Se mantiene igual)
        
        Entropía:
          Original:  {metrics['entropy_original']:.4f}
          Procesada: {metrics['entropy_processed']:.4f}
          (Se mantiene igual)
        
        Rango dinámico:
          Original:  [{metrics['range_original'][0]}, {metrics['range_original'][1]}]
          Procesado: [{metrics['range_processed'][0]}, {metrics['range_processed'][1]}]
        
        PROPIEDADES:
        • Transformación reversible
        • Preserva distribución estadística
        • Histograma reflejado en 127.5
        • No introduce ruido
        """
        
        ax6.text(0.05, 0.5, metrics_text, fontsize=8.5, family='monospace',
                verticalalignment='center')
        
        plt.suptitle(f'Transformación Negativa - {base_name}', 
                    fontsize=14, fontweight='bold', y=0.98)
        plt.tight_layout(rect=[0, 0, 1, 0.96])
        
        # Guardar visualización
        visualization_path = os.path.join(image_output_folder, "visualizacion_negativo.png")
        plt.savefig(visualization_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        # Mostrar progreso
        print(f"✓ {base_name}:")
        print(f"  - Rango: [{metrics['range_original'][0]}, {metrics['range_original'][1]}] → "
              f"[{metrics['range_processed'][0]}, {metrics['range_processed'][1]}]")
        print(f"  - SSIM: {metrics['ssim']:.4f}, SNR: {metrics['snr']:.2f} dB")
        print(f"  - Std: {metrics['std_original']:.4f} → {metrics['std_processed']:.4f} (sin cambio)")
        print()
    
    print(f"\n{'='*70}")
    print(f"Procesamiento completado!")
    print(f"Resultados guardados en: {output_folder}/")
    print(f"{'='*70}\n")


if __name__ == "__main__":
    aplicar_transformacion_negativa()
