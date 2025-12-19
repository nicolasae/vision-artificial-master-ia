"""
Utilidades Comunes para Procesamiento de Imágenes
==================================================

Módulo que contiene funciones optimizadas y reutilizables para todas las
técnicas de procesamiento de imágenes.

Funciones principales:
---------------------
- load_image_grayscale: Carga y convierte imágenes a escala de grises
- calculate_metrics: Calcula métricas de calidad de imagen
- save_results: Guarda imágenes y métricas procesadas
- create_visualization: Genera visualizaciones comparativas

Autor: Sistema de Procesamiento de Imágenes
Fecha: Diciembre 2025
Versión: 2.0 (Optimizada)
"""

import numpy as np
import matplotlib.pyplot as plt
from PIL import Image
from skimage.metrics import structural_similarity as ssim
from typing import Tuple, Dict, Optional, Union
import os


class ImageProcessor:
    """
    Clase para procesamiento centralizado de imágenes.
    
    Atributos:
    ----------
    RGB_WEIGHTS : tuple
        Pesos ITU-R BT.601 para conversión RGB a escala de grises
    NBINS : int
        Número de bins para cálculo de histogramas
    EPS : float
        Epsilon para evitar divisiones por cero
    """
    
    # Constantes de clase
    RGB_WEIGHTS = (0.299, 0.587, 0.114)  # Pesos ITU-R BT.601
    NBINS = 256
    EPS = np.finfo(float).eps
    
    @staticmethod
    def load_image_grayscale(image_path: str, normalize: bool = True) -> np.ndarray:
        """
        Carga una imagen y la convierte a escala de grises de forma optimizada.
        
        Parámetros:
        -----------
        image_path : str
            Ruta completa al archivo de imagen
        normalize : bool, optional (default=True)
            Si True, normaliza valores a [0,1]
            Si False, mantiene valores en [0,255]
        
        Retorna:
        --------
        np.ndarray
            Imagen en escala de grises como array NumPy
            - Si normalize=True: float64 en rango [0,1]
            - Si normalize=False: float64 en rango [0,255]
        
        Raises:
        -------
        FileNotFoundError
            Si el archivo de imagen no existe
        ValueError
            Si la imagen no puede ser cargada o procesada
        
        Ejemplos:
        ---------
        >>> img = ImageProcessor.load_image_grayscale('imagen.png')
        >>> print(img.dtype, img.min(), img.max())
        float64 0.0 1.0
        
        >>> img_255 = ImageProcessor.load_image_grayscale('imagen.png', normalize=False)
        >>> print(img_255.dtype, img_255.min(), img_255.max())
        float64 0.0 255.0
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"No se encontró el archivo: {image_path}")
        
        try:
            img = Image.open(image_path)
            
            # Convertir a escala de grises según el modo de la imagen
            if img.mode == 'L':
                # Ya está en escala de grises
                img_gray = np.array(img, dtype=np.float64)
            elif img.mode in ('RGB', 'RGBA'):
                # Conversión RGB a escala de grises usando pesos ITU-R BT.601
                # Y = 0.299*R + 0.587*G + 0.114*B
                img_array = np.array(img, dtype=np.float64)
                img_gray = (ImageProcessor.RGB_WEIGHTS[0] * img_array[:, :, 0] +
                           ImageProcessor.RGB_WEIGHTS[1] * img_array[:, :, 1] +
                           ImageProcessor.RGB_WEIGHTS[2] * img_array[:, :, 2])
            else:
                # Convertir a RGB primero si es otro modo
                img = img.convert('RGB')
                img_array = np.array(img, dtype=np.float64)
                img_gray = (ImageProcessor.RGB_WEIGHTS[0] * img_array[:, :, 0] +
                           ImageProcessor.RGB_WEIGHTS[1] * img_array[:, :, 1] +
                           ImageProcessor.RGB_WEIGHTS[2] * img_array[:, :, 2])
            
            # Normalizar si es necesario
            if normalize:
                if img_gray.max() > 1.0:
                    img_gray = img_gray / 255.0
            else:
                if img_gray.max() <= 1.0:
                    img_gray = img_gray * 255.0
            
            return img_gray
            
        except Exception as e:
            raise ValueError(f"Error al procesar la imagen {image_path}: {str(e)}")
    
    @staticmethod
    def calculate_metrics(img_original: np.ndarray, 
                         img_processed: np.ndarray,
                         data_range: float = 1.0) -> Dict[str, Union[float, Dict]]:
        """
        Calcula métricas de calidad completas entre imagen original y procesada.
        
        Métricas calculadas:
        -------------------
        1. **Rango dinámico**: Amplitud de intensidades (max - min)
        2. **Desviación estándar**: Dispersión de valores (medida de contraste)
        3. **Entropía**: Contenido de información (H = -Σ p*log2(p))
        4. **Contraste Michelson**: (Imax - Imin) / (Imax + Imin)
        5. **Uniformidad del histograma**: 1 - std(histograma)
        6. **SSIM**: Similitud estructural (rango [-1, 1])
        7. **SNR**: Relación señal-ruido en dB
        8. **PSNR**: Peak Signal-to-Noise Ratio en dB
        
        Parámetros:
        -----------
        img_original : np.ndarray
            Imagen original (referencia)
        img_processed : np.ndarray
            Imagen procesada a evaluar
        data_range : float, optional (default=1.0)
            Rango de datos de las imágenes (1.0 para [0,1], 255 para [0,255])
        
        Retorna:
        --------
        dict
            Diccionario estructurado con:
            - 'original': dict con métricas de la imagen original
            - 'processed': dict con métricas de la imagen procesada
            - 'difference': dict con diferencias entre métricas
            - 'ssim': float, índice de similitud estructural
            - 'snr': float, relación señal-ruido en dB
            - 'psnr': float, PSNR en dB
        
        Ejemplos:
        ---------
        >>> img_orig = np.random.rand(100, 100)
        >>> img_proc = img_orig * 1.2
        >>> metrics = ImageProcessor.calculate_metrics(img_orig, img_proc)
        >>> print(f"SSIM: {metrics['ssim']:.4f}")
        >>> print(f"SNR: {metrics['snr']:.2f} dB")
        """
        # Asegurar que ambas imágenes tengan el mismo tipo de datos
        img_original = img_original.astype(np.float64)
        img_processed = img_processed.astype(np.float64)
        
        # Calcular histogramas normalizados
        hist_orig, _ = np.histogram(img_original, bins=ImageProcessor.NBINS, 
                                    range=(0, data_range))
        hist_proc, _ = np.histogram(img_processed, bins=ImageProcessor.NBINS, 
                                    range=(0, data_range))
        
        p_orig = hist_orig / img_original.size
        p_proc = hist_proc / img_processed.size
        
        # ---- MÉTRICAS BÁSICAS ---- #
        
        # Rango dinámico
        range_orig = np.ptp(img_original)  # ptp = peak-to-peak (max - min)
        range_proc = np.ptp(img_processed)
        
        # Desviación estándar (medida de contraste)
        std_orig = np.std(img_original)
        std_proc = np.std(img_processed)
        
        # Entropía (contenido de información)
        entropy_orig = -np.sum(p_orig * np.log2(p_orig + ImageProcessor.EPS))
        entropy_proc = -np.sum(p_proc * np.log2(p_proc + ImageProcessor.EPS))
        
        # Contraste Michelson
        max_orig, min_orig = np.max(img_original), np.min(img_original)
        max_proc, min_proc = np.max(img_processed), np.min(img_processed)
        
        michelson_orig = (max_orig - min_orig) / (max_orig + min_orig + ImageProcessor.EPS)
        michelson_proc = (max_proc - min_proc) / (max_proc + min_proc + ImageProcessor.EPS)
        
        # Uniformidad del histograma
        hist_uniformity_orig = 1 - np.std(p_orig)
        hist_uniformity_proc = 1 - np.std(p_proc)
        
        # ---- MÉTRICAS DE SIMILITUD ---- #
        
        # SSIM (Structural Similarity Index)
        # Ajustar win_size para imágenes pequeñas
        min_dim = min(img_original.shape[0], img_original.shape[1])
        win_size = min(7, min_dim if min_dim % 2 == 1 else min_dim - 1)
        win_size = max(3, win_size)  # Mínimo 3x3
        
        try:
            if len(img_original.shape) == 3:
                ssim_val = ssim(img_original, img_processed, data_range=data_range,
                              channel_axis=2, win_size=win_size)
            else:
                ssim_val = ssim(img_original, img_processed, data_range=data_range,
                              win_size=win_size)
        except ValueError:
            # Si falla SSIM, retornar NaN
            ssim_val = np.nan
        
        # SNR (Signal-to-Noise Ratio)
        signal_power = np.sum(img_processed ** 2)
        ref_power = np.sum(img_original ** 2)
        snr_val = 10 * np.log10(signal_power / (ref_power + ImageProcessor.EPS))
        
        # PSNR (Peak Signal-to-Noise Ratio)
        mse = np.mean((img_original - img_processed) ** 2)
        if mse == 0:
            psnr_val = np.inf
        else:
            psnr_val = 10 * np.log10((data_range ** 2) / mse)
        
        # ---- RESULTADO ESTRUCTURADO ---- #
        metrics = {
            'original': {
                'range': range_orig,
                'std': std_orig,
                'entropy': entropy_orig,
                'michelson': michelson_orig,
                'hist_uniformity': hist_uniformity_orig,
                'min': min_orig,
                'max': max_orig,
                'mean': np.mean(img_original)
            },
            'processed': {
                'range': range_proc,
                'std': std_proc,
                'entropy': entropy_proc,
                'michelson': michelson_proc,
                'hist_uniformity': hist_uniformity_proc,
                'min': min_proc,
                'max': max_proc,
                'mean': np.mean(img_processed)
            },
            'difference': {
                'range': range_proc - range_orig,
                'std': std_proc - std_orig,
                'entropy': entropy_proc - entropy_orig,
                'michelson': michelson_proc - michelson_orig,
                'hist_uniformity': hist_uniformity_proc - hist_uniformity_orig
            },
            'ssim': ssim_val,
            'snr': snr_val,
            'psnr': psnr_val
        }
        
        return metrics
    
    @staticmethod
    def save_image(image: np.ndarray, output_path: str, data_range: float = 1.0) -> None:
        """
        Guarda una imagen normalizada como archivo PNG.
        
        Parámetros:
        -----------
        image : np.ndarray
            Imagen a guardar (float64)
        output_path : str
            Ruta completa donde guardar la imagen
        data_range : float, optional (default=1.0)
            Rango de datos de la imagen (1.0 para [0,1], 255 para [0,255])
        
        Raises:
        -------
        IOError
            Si no se puede escribir el archivo
        """
        # Crear directorio si no existe
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        # Convertir a uint8
        if data_range == 1.0:
            img_uint8 = (np.clip(image, 0, 1) * 255).astype(np.uint8)
        else:
            img_uint8 = np.clip(image, 0, 255).astype(np.uint8)
        
        # Guardar imagen
        Image.fromarray(img_uint8).save(output_path)
    
    @staticmethod
    def create_comparison_plot(img_original: np.ndarray,
                              img_processed: np.ndarray,
                              metrics: Dict,
                              title: str,
                              transformation_func=None,
                              data_range: float = 1.0,
                              output_path: Optional[str] = None) -> None:
        """
        Crea una visualización comparativa completa de 6 paneles.
        
        Paneles generados:
        -----------------
        1. Función de transformación (si se provee)
        2. Imagen original
        3. Imagen procesada
        4. Histogramas comparativos
        5. Diferencia absoluta
        6. Tabla de métricas
        
        Parámetros:
        -----------
        img_original : np.ndarray
            Imagen original
        img_processed : np.ndarray
            Imagen procesada
        metrics : dict
            Diccionario de métricas calculadas
        title : str
            Título principal de la visualización
        transformation_func : callable, optional
            Función que genera el gráfico de transformación
            Firma: transformation_func(ax) donde ax es el eje de matplotlib
        data_range : float, optional (default=1.0)
            Rango de datos (1.0 o 255)
        output_path : str, optional
            Si se especifica, guarda la figura en esta ruta
        """
        fig = plt.figure(figsize=(18, 10))
        
        # Panel 1: Función de transformación
        ax1 = plt.subplot(2, 3, 1)
        if transformation_func is not None:
            transformation_func(ax1, data_range)
        else:
            ax1.text(0.5, 0.5, 'Transformación\nNo especificada',
                    ha='center', va='center', fontsize=12)
            ax1.axis('off')
        
        # Panel 2: Imagen original
        ax2 = plt.subplot(2, 3, 2)
        im2 = ax2.imshow(img_original, cmap='gray', vmin=0, vmax=data_range)
        ax2.set_title(f'Imagen Original\nRango: [{metrics["original"]["min"]:.2f}, '
                     f'{metrics["original"]["max"]:.2f}]',
                     fontsize=10, fontweight='bold')
        ax2.axis('off')
        plt.colorbar(im2, ax=ax2, fraction=0.046, pad=0.04)
        
        # Panel 3: Imagen procesada
        ax3 = plt.subplot(2, 3, 3)
        im3 = ax3.imshow(img_processed, cmap='gray', vmin=0, vmax=data_range)
        ax3.set_title(f'Imagen Procesada\nRango: [{metrics["processed"]["min"]:.2f}, '
                     f'{metrics["processed"]["max"]:.2f}]',
                     fontsize=10, fontweight='bold')
        ax3.axis('off')
        plt.colorbar(im3, ax=ax3, fraction=0.046, pad=0.04)
        
        # Panel 4: Histogramas comparativos
        ax4 = plt.subplot(2, 3, 4)
        x = np.linspace(0, data_range, 512)
        hist_orig, _ = np.histogram(img_original, bins=512, range=(0, data_range))
        hist_proc, _ = np.histogram(img_processed, bins=512, range=(0, data_range))
        hist_orig = hist_orig / img_original.size
        hist_proc = hist_proc / img_processed.size
        
        ax4.plot(x, hist_orig, 'k-', label='Original', linewidth=1.8, alpha=0.7)
        ax4.plot(x, hist_proc, 'b-', label='Procesada', linewidth=1.8, alpha=0.7)
        ax4.set_xlabel('Intensidad', fontsize=11)
        ax4.set_ylabel('Frecuencia Normalizada', fontsize=11)
        ax4.set_title('Comparación de Histogramas', fontsize=12, fontweight='bold')
        ax4.set_xlim([0, data_range])
        ax4.legend(loc='best', fontsize=9)
        ax4.grid(True, alpha=0.3)
        
        # Panel 5: Diferencia absoluta
        ax5 = plt.subplot(2, 3, 5)
        diff_img = np.abs(img_processed - img_original)
        im5 = ax5.imshow(diff_img, cmap='hot', vmin=0, vmax=data_range * 0.5)
        ax5.set_title(f'Diferencia Absoluta\nMax: {np.max(diff_img):.4f}',
                     fontsize=10, fontweight='bold')
        ax5.axis('off')
        plt.colorbar(im5, ax=ax5, fraction=0.046, pad=0.04)
        
        # Panel 6: Métricas
        ax6 = plt.subplot(2, 3, 6)
        ax6.axis('off')
        
        metrics_text = f"""
        MÉTRICAS DE CALIDAD
        {'='*40}
        
        SSIM: {metrics['ssim']:.4f}
        SNR: {metrics['snr']:.2f} dB
        PSNR: {metrics['psnr']:.2f} dB
        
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
        """
        
        ax6.text(0.05, 0.5, metrics_text, fontsize=8.5, family='monospace',
                verticalalignment='center')
        
        plt.suptitle(title, fontsize=14, fontweight='bold', y=0.98)
        plt.tight_layout(rect=[0, 0, 1, 0.96])
        
        if output_path:
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            plt.savefig(output_path, dpi=150, bbox_inches='tight')
            plt.close()
        else:
            plt.show()


# Funciones de conveniencia para transformaciones comunes
def apply_gamma_correction(image: np.ndarray, gamma: float, c: float = 1.0) -> np.ndarray:
    """
    Aplica corrección gamma a una imagen.
    
    Fórmula: s = c * r^gamma
    
    Parámetros:
    -----------
    image : np.ndarray
        Imagen normalizada [0,1]
    gamma : float
        Valor gamma (< 1 aclara, > 1 oscurece)
    c : float, optional (default=1.0)
        Constante de escala
    
    Retorna:
    --------
    np.ndarray
        Imagen con corrección gamma aplicada
    """
    return c * np.power(image, gamma)


def apply_log_transform(image: np.ndarray, c: float = 1.0) -> np.ndarray:
    """
    Aplica transformación logarítmica a una imagen.
    
    Fórmula: s = c * log(1 + r)
    
    Parámetros:
    -----------
    image : np.ndarray
        Imagen normalizada [0,1]
    c : float, optional (default=1.0)
        Constante de escala
    
    Retorna:
    --------
    np.ndarray
        Imagen con transformación logarítmica aplicada
    """
    return c * np.log1p(image)


def apply_negative_transform(image: np.ndarray, L: float = 256) -> np.ndarray:
    """
    Aplica transformación negativa a una imagen.
    
    Fórmula: s = (L - 1) - r
    
    Parámetros:
    -----------
    image : np.ndarray
        Imagen en rango [0, L-1]
    L : float, optional (default=256)
        Nivel máximo de intensidad
    
    Retorna:
    --------
    np.ndarray
        Imagen invertida
    """
    return (L - 1) - image
