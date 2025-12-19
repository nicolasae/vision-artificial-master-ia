"""
Estiramiento de Contraste No Lineal (Non-Linear Contrast Stretching)
=====================================================================

Este script implementa la técnica de estiramiento de contraste no lineal
usando una función sigmoide, que modifica el contraste de forma selectiva
(comprime extremos, estira el centro).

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
        Imagen original (formato float, rango [0,1])
    I_proc : ndarray
        Imagen procesada (formato float, rango [0,1])
    
    Retorna:
    --------
    dict : Diccionario con métricas para original, procesada y diferencias
    """
    # Asegurar que ambas imágenes estén en el rango [0, 1]
    I_orig = I_orig.astype(np.float64)
    I_proc = I_proc.astype(np.float64)
    
    # Número de niveles para histograma
    nbins = 256
    
    # Calcular histogramas normalizados
    p_orig, _ = np.histogram(I_orig, bins=nbins, range=(0, 1))
    p_proc, _ = np.histogram(I_proc, bins=nbins, range=(0, 1))
    
    # Normalizar histogramas
    p_orig = p_orig / I_orig.size
    p_proc = p_proc / I_proc.size
    
    # ---- MÉTRICAS ---- #
    
    # Rango dinámico
    range_orig = np.max(I_orig) - np.min(I_orig)
    range_proc = np.max(I_proc) - np.min(I_proc)
    
    # Desviación estándar
    std_orig = np.std(I_orig)
    std_proc = np.std(I_proc)
    
    # Entropía
    # Evitar log2(0) sumando eps
    entropy_orig = -np.sum(p_orig * np.log2(p_orig + np.finfo(float).eps))
    entropy_proc = -np.sum(p_proc * np.log2(p_proc + np.finfo(float).eps))
    
    # Contraste Michelson
    # Fórmula: (I_max - I_min) / (I_max + I_min)
    michelson_orig = ((np.max(I_orig) - np.min(I_orig)) / 
                     (np.max(I_orig) + np.min(I_orig) + np.finfo(float).eps))
    michelson_proc = ((np.max(I_proc) - np.min(I_proc)) / 
                     (np.max(I_proc) + np.min(I_proc) + np.finfo(float).eps))
    
    # Uniformidad del histograma
    # Mayor uniformidad = histograma más plano
    hist_uniformity_orig = 1 - np.std(p_orig)
    hist_uniformity_proc = 1 - np.std(p_proc)
    
    # SSIM (Structural Similarity Index)
    # Ajustar win_size si la imagen es muy pequeña
    min_dim = min(I_orig.shape[0], I_orig.shape[1])
    win_size = min(7, min_dim if min_dim % 2 == 1 else min_dim - 1)
    if win_size < 3:
        win_size = 3
    ssim_val = ssim(I_proc, I_orig, data_range=1.0, win_size=win_size)
    
    # SNR (Signal-to-Noise Ratio)
    noise = I_proc - I_orig
    signal_power = np.sum(I_orig ** 2)
    noise_power = np.sum(noise ** 2)
    snr_val = 10 * np.log10(signal_power / (noise_power + np.finfo(float).eps))
    
    # ---- RESULTADO ---- #
    metrics = {
        'original': {
            'range': range_orig,
            'std': std_orig,
            'entropy': entropy_orig,
            'michelson': michelson_orig,
            'hist_uniformity': hist_uniformity_orig
        },
        'processed': {
            'range': range_proc,
            'std': std_proc,
            'entropy': entropy_proc,
            'michelson': michelson_proc,
            'hist_uniformity': hist_uniformity_proc
        },
        'difference': {
            'range': range_proc - range_orig,
            'std': std_proc - std_orig,
            'entropy': entropy_proc - entropy_orig,
            'michelson': michelson_proc - michelson_orig,
            'hist_uniformity': hist_uniformity_proc - hist_uniformity_orig
        },
        'ssim': ssim_val,
        'snr': snr_val  # en dB
    }
    
    return metrics


def aplicar_estiramiento_no_lineal():
    """
    Aplica estiramiento de contraste no lineal (sigmoide) a todas las imágenes
    en la carpeta imagenes_seleccionadas/.
    
    El estiramiento no lineal usa una función sigmoide que:
    - Comprime los extremos (valores muy oscuros y muy claros)
    - Estira el centro (valores alrededor del umbral K)
    
    Fórmula: s = a / (1 + (K/r)^e)
    donde:
        a = Factor de escala (límite superior)
        K = Punto medio o umbral (controla dónde ocurre el mayor cambio)
        e = Exponente (controla qué tan empinada es la curva)
        r = Intensidad original
        s = Intensidad procesada
    """
    # Crear carpeta de salida si no existe
    output_folder = "estiramiento_no_lineal"
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
        print(f"Carpeta creada: {output_folder}/")
    
    # Obtener todas las imágenes PNG de la carpeta imagenes_seleccionadas
    input_folder = "imagenes_seleccionadas"
    image_files = glob.glob(os.path.join(input_folder, "*.png"))
    
    if not image_files:
        print(f"No se encontraron imágenes PNG en {input_folder}/")
        return
    
    print(f"\nProcesando {len(image_files)} imágenes con estiramiento no lineal...\n")
    
    # Parámetros del estiramiento no lineal (función sigmoide)
    a = 1       # Límite superior (mantiene el rango [0,1])
    K = 0.15    # Punto medio - valores cercanos a 0.15 sufren el mayor cambio
    e = 1.5     # Exponente - controla qué tan empinada es la curva
    
    for image_path in image_files:
        # Obtener nombre base del archivo sin extensión
        base_name = os.path.splitext(os.path.basename(image_path))[0]
        
        # Crear subcarpeta para esta imagen
        image_output_folder = os.path.join(output_folder, base_name)
        if not os.path.exists(image_output_folder):
            os.makedirs(image_output_folder)
        
        # Cargar imagen y convertir a formato double [0,1]
        # im2double es CRUCIAL: convierte enteros a decimales entre 0.0 y 1.0
        # Esto es necesario porque la fórmula matemática usa divisiones y potencias
        # que fallarían o perderían precisión con números enteros
        img = Image.open(image_path)
        
        # Convertir RGB a escala de grises usando pesos ITU-R BT.601
        if img.mode == 'RGB':
            img_array = np.array(img).astype(np.float64) / 255.0
            img_gray = 0.299 * img_array[:,:,0] + 0.587 * img_array[:,:,1] + 0.114 * img_array[:,:,2]
        elif img.mode == 'RGBA':
            img_array = np.array(img).astype(np.float64) / 255.0
            img_gray = 0.299 * img_array[:,:,0] + 0.587 * img_array[:,:,1] + 0.114 * img_array[:,:,2]
        elif img.mode == 'L':
            img_gray = np.array(img).astype(np.float64) / 255.0
        else:
            # Convertir a RGB primero si es otro modo
            img = img.convert('RGB')
            img_array = np.array(img).astype(np.float64) / 255.0
            img_gray = 0.299 * img_array[:,:,0] + 0.587 * img_array[:,:,1] + 0.114 * img_array[:,:,2]
        
        # Verificar que la imagen tenga dimensiones suficientes
        if img_gray.shape[0] < 7 or img_gray.shape[1] < 7:
            print(f"  ⚠ Saltando {base_name}: imagen demasiado pequeña ({img_gray.shape[0]}x{img_gray.shape[1]})")
            continue
        
        # Aplicar estiramiento no lineal de contraste (Sigmoide)
        # Fórmula: s = a / (1 + (K/r)^e)
        #
        # Explicación de la operación:
        # (K / img_gray) : Divide K por cada píxel de la imagen
        # ** e           : Eleva el resultado a la potencia 'e'
        # 1 + ...        : Suma 1 al resultado
        # a / ...        : Divide 'a' por todo lo anterior
        #
        # Resultado:
        # - Los píxeles oscuros se comprimen hacia el negro
        # - Los píxeles claros se comprimen hacia el blanco
        # - Se estira el contraste alrededor del valor K
        
        # Evitar división por cero agregando un epsilon pequeño
        img_stretched = a / (1 + (K / (img_gray + np.finfo(float).eps)) ** e)
        
        # Calcular métricas comparativas
        metrics = compare_intensity_metrics(img_gray, img_stretched)
        
        # Guardar imagen procesada
        output_image_path = os.path.join(image_output_folder, "imagen_estirada_no_lineal.png")
        img_stretched_uint8 = (img_stretched * 255).astype(np.uint8)
        Image.fromarray(img_stretched_uint8).save(output_image_path)
        
        # Guardar métricas en archivo de texto
        metrics_path = os.path.join(image_output_folder, "metricas_estiramiento_no_lineal.txt")
        with open(metrics_path, 'w', encoding='utf-8') as f:
            f.write("=" * 70 + "\n")
            f.write(f"MÉTRICAS DE ESTIRAMIENTO NO LINEAL - {base_name}\n")
            f.write("=" * 70 + "\n\n")
            
            f.write("ESTIRAMIENTO NO LINEAL (SIGMOIDE):\n")
            f.write("-" * 70 + "\n")
            f.write(f"Fórmula: s = a / (1 + (K/r)^e)\n")
            f.write(f"Parámetros: a={a}, K={K}, e={e}\n\n")
            f.write("Comportamiento:\n")
            f.write("  • Comprime los extremos (valores muy oscuros y muy claros)\n")
            f.write("  • Estira el centro (valores alrededor del umbral K={K})\n")
            f.write("  • La curva sigmoide crea una transición suave en forma de 'S'\n\n")
            
            f.write("MÉTRICAS ORIGINALES:\n")
            f.write("-" * 70 + "\n")
            f.write(f"Rango dinámico:        {metrics['original']['range']:.4f}\n")
            f.write(f"Desviación estándar:   {metrics['original']['std']:.4f}\n")
            f.write(f"Entropía:              {metrics['original']['entropy']:.4f}\n")
            f.write(f"Contraste Michelson:   {metrics['original']['michelson']:.4f}\n")
            f.write(f"Uniformidad hist.:     {metrics['original']['hist_uniformity']:.4f}\n\n")
            
            f.write("MÉTRICAS PROCESADAS:\n")
            f.write("-" * 70 + "\n")
            f.write(f"Rango dinámico:        {metrics['processed']['range']:.4f}\n")
            f.write(f"Desviación estándar:   {metrics['processed']['std']:.4f}\n")
            f.write(f"Entropía:              {metrics['processed']['entropy']:.4f}\n")
            f.write(f"Contraste Michelson:   {metrics['processed']['michelson']:.4f}\n")
            f.write(f"Uniformidad hist.:     {metrics['processed']['hist_uniformity']:.4f}\n\n")
            
            f.write("DIFERENCIAS (Procesada - Original):\n")
            f.write("-" * 70 + "\n")
            f.write(f"Δ Rango dinámico:      {metrics['difference']['range']:+.4f}\n")
            f.write(f"Δ Desviación estándar: {metrics['difference']['std']:+.4f}\n")
            f.write(f"  → {'Aumento' if metrics['difference']['std'] > 0 else 'Disminución'} ")
            f.write(f"de contraste\n\n")
            f.write(f"Δ Entropía:            {metrics['difference']['entropy']:+.4f}\n")
            f.write(f"  → {'Más' if metrics['difference']['entropy'] > 0 else 'Menos'} ")
            f.write(f"información en la imagen\n\n")
            f.write(f"Δ Contraste Michelson: {metrics['difference']['michelson']:+.4f}\n")
            f.write(f"Δ Uniformidad hist.:   {metrics['difference']['hist_uniformity']:+.4f}\n\n")
            
            f.write("MÉTRICAS DE CALIDAD:\n")
            f.write("-" * 70 + "\n")
            f.write(f"SSIM (similitud estructural): {metrics['ssim']:.4f}\n")
            f.write("  → Valor cercano a 1 indica alta similitud con la original\n\n")
            
            f.write(f"SNR (relación señal-ruido): {metrics['snr']:.2f} dB\n")
            if metrics['snr'] > 20:
                f.write("  → SNR alto: buena calidad de procesamiento\n\n")
            elif metrics['snr'] > 10:
                f.write("  → SNR medio: calidad aceptable\n\n")
            else:
                f.write("  → SNR bajo: posible degradación\n\n")
            
            f.write("INTERPRETACIÓN:\n")
            f.write("-" * 70 + "\n")
            f.write("El estiramiento no lineal (sigmoide) modifica el contraste de\n")
            f.write("forma selectiva, creando una curva en 'S':\n\n")
            f.write("• ZONA OSCURA (r < K): Compresión hacia el negro\n")
            f.write(f"  Los valores por debajo de K={K} se comprimen, reduciendo\n")
            f.write("  la variabilidad en las sombras.\n\n")
            f.write(f"• ZONA MEDIA (r ≈ K={K}): Estiramiento máximo\n")
            f.write(f"  Los valores cercanos a K={K} experimentan el mayor cambio\n")
            f.write("  de contraste, mejorando la visibilidad de detalles.\n\n")
            f.write("• ZONA CLARA (r > K): Compresión hacia el blanco\n")
            f.write(f"  Los valores por encima de K={K} se comprimen, reduciendo\n")
            f.write("  la variabilidad en las altas luces.\n\n")
            f.write(f"El exponente e={e} controla la pendiente de la transición.\n")
            f.write("Valores más altos de 'e' crean cambios más bruscos (casi binarios).\n")
        
        # Crear visualización comparativa
        fig = plt.figure(figsize=(18, 10))
        
        # Gráfica 1: Función de estiramiento no lineal
        ax1 = plt.subplot(2, 3, 1)
        # Crear vector de intensidades [0, 1]
        r = np.linspace(0.001, 1, 1000)  # Evitar 0 para prevenir división por cero
        # Aplicar función sigmoide
        s = a / (1 + (K / r) ** e)
        ax1.plot(r, s, 'b-', linewidth=2.5, label=f'a={a}, K={K}, e={e}')
        # Línea diagonal (identidad) para referencia
        ax1.plot([0, 1], [0, 1], 'k--', linewidth=1, alpha=0.5, label='Identidad (sin cambio)')
        # Línea vertical en K para mostrar el punto medio
        ax1.axvline(x=K, color='r', linestyle=':', linewidth=1.5, alpha=0.7, label=f'K={K}')
        ax1.set_xlabel('Intensidad Original (r)', fontsize=11)
        ax1.set_ylabel('Intensidad Procesada (s)', fontsize=11)
        ax1.set_title('Función Sigmoide de Estiramiento No Lineal', fontsize=12, fontweight='bold')
        ax1.set_xlim([0, 1])
        ax1.set_ylim([0, 1])
        ax1.legend(loc='upper left', fontsize=9)
        ax1.grid(True, alpha=0.3)
        
        # Gráfica 2: Imagen original
        ax2 = plt.subplot(2, 3, 2)
        im2 = ax2.imshow(img_gray, cmap='gray', vmin=0, vmax=1)
        ax2.set_title(f'Imagen Original\nRango: [{np.min(img_gray):.2f}, {np.max(img_gray):.2f}]', 
                     fontsize=10, fontweight='bold')
        ax2.axis('off')
        plt.colorbar(im2, ax=ax2, fraction=0.046, pad=0.04)
        
        # Gráfica 3: Imagen procesada (estirada no linealmente)
        ax3 = plt.subplot(2, 3, 3)
        im3 = ax3.imshow(img_stretched, cmap='gray', vmin=0, vmax=1)
        ax3.set_title(f'Imagen Estirada (No Lineal)\nRango: [{np.min(img_stretched):.2f}, {np.max(img_stretched):.2f}]', 
                     fontsize=10, fontweight='bold')
        ax3.axis('off')
        plt.colorbar(im3, ax=ax3, fraction=0.046, pad=0.04)
        
        # Gráfica 4: Histogramas comparativos
        ax4 = plt.subplot(2, 3, 4)
        x = np.linspace(0, 1, 512)
        hist_orig, bins_orig = np.histogram(img_gray, bins=512, range=(0, 1))
        hist_stretched, bins_stretched = np.histogram(img_stretched, bins=512, range=(0, 1))
        
        # Normalizar histogramas
        hist_orig = hist_orig / img_gray.size
        hist_stretched = hist_stretched / img_stretched.size
        
        ax4.plot(x, hist_orig, 'k-', label='Original', linewidth=1.8, alpha=0.7)
        ax4.plot(x, hist_stretched, 'b-', label='Estirada (No Lineal)', linewidth=1.8, alpha=0.7)
        # Línea vertical en K
        ax4.axvline(x=K, color='r', linestyle=':', linewidth=1.5, alpha=0.7, label=f'Umbral K={K}')
        ax4.set_xlabel('Intensidad', fontsize=11)
        ax4.set_ylabel('Frecuencia Normalizada', fontsize=11)
        ax4.set_title('Comparación de Histogramas', fontsize=12, fontweight='bold')
        ax4.set_xlim([0, 1])
        ax4.legend(loc='upper right', fontsize=9)
        ax4.grid(True, alpha=0.3)
        
        # Gráfica 5: Diferencia absoluta
        ax5 = plt.subplot(2, 3, 5)
        diff_img = np.abs(img_stretched - img_gray)
        im5 = ax5.imshow(diff_img, cmap='hot', vmin=0, vmax=0.5)
        ax5.set_title(f'Diferencia Absoluta\nMax: {np.max(diff_img):.4f}', 
                     fontsize=10, fontweight='bold')
        ax5.axis('off')
        plt.colorbar(im5, ax=ax5, fraction=0.046, pad=0.04)
        
        # Gráfica 6: Métricas de calidad
        ax6 = plt.subplot(2, 3, 6)
        ax6.axis('off')
        
        metrics_text = f"""
        MÉTRICAS DE CALIDAD
        {'='*35}
        
        SSIM: {metrics['ssim']:.4f}
        SNR: {metrics['snr']:.2f} dB
        
        Desviación estándar:
          Original:  {metrics['original']['std']:.4f}
          Procesada: {metrics['processed']['std']:.4f}
          Δ: {metrics['difference']['std']:+.4f}
        
        Entropía:
          Original:  {metrics['original']['entropy']:.4f}
          Procesada: {metrics['processed']['entropy']:.4f}
          Δ: {metrics['difference']['entropy']:+.4f}
        
        Contraste Michelson:
          Original:  {metrics['original']['michelson']:.4f}
          Procesada: {metrics['processed']['michelson']:.4f}
          Δ: {metrics['difference']['michelson']:+.4f}
        
        Rango dinámico:
          Original:  {metrics['original']['range']:.4f}
          Procesada: {metrics['processed']['range']:.4f}
          Δ: {metrics['difference']['range']:+.4f}
        
        Uniformidad histograma:
          Original:  {metrics['original']['hist_uniformity']:.4f}
          Procesada: {metrics['processed']['hist_uniformity']:.4f}
          Δ: {metrics['difference']['hist_uniformity']:+.4f}
        """
        
        ax6.text(0.05, 0.5, metrics_text, fontsize=8.5, family='monospace',
                verticalalignment='center')
        
        plt.suptitle(f'Estiramiento No Lineal (Sigmoide) - {base_name}\n' + 
                    f'Parámetros: a={a}, K={K}, e={e}', 
                    fontsize=14, fontweight='bold', y=0.98)
        plt.tight_layout(rect=[0, 0, 1, 0.96])
        
        # Guardar visualización
        visualization_path = os.path.join(image_output_folder, "visualizacion_estiramiento_no_lineal.png")
        plt.savefig(visualization_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        # Mostrar progreso
        print(f"✓ {base_name}:")
        print(f"  - Rango: [{np.min(img_gray):.4f}, {np.max(img_gray):.4f}] → "
              f"[{np.min(img_stretched):.4f}, {np.max(img_stretched):.4f}]")
        print(f"  - SSIM: {metrics['ssim']:.4f}, SNR: {metrics['snr']:.2f} dB")
        print(f"  - Std: {metrics['original']['std']:.4f} → {metrics['processed']['std']:.4f} "
              f"({metrics['difference']['std']:+.4f})")
        print(f"  - Michelson: {metrics['original']['michelson']:.4f} → "
              f"{metrics['processed']['michelson']:.4f} ({metrics['difference']['michelson']:+.4f})")
        print()
    
    print(f"\n{'='*70}")
    print(f"Procesamiento completado!")
    print(f"Resultados guardados en: {output_folder}/")
    print(f"{'='*70}\n")


if __name__ == "__main__":
    aplicar_estiramiento_no_lineal()
