"""
Visualizador Comparativo de Resultados
=======================================

Este script genera visualizaciones comparativas entre múltiples técnicas
de procesamiento de imágenes para facilitar la selección de la mejor técnica.

Autor: Sistema de Procesamiento de Imágenes
Fecha: Diciembre 2025
"""

import os
import glob
import numpy as np
import matplotlib.pyplot as plt
from PIL import Image
from pathlib import Path


class VisualizadorComparativo:
    """Clase para generar visualizaciones comparativas de resultados"""
    
    def __init__(self):
        self.carpetas_tecnicas = {
            'gamma': 'correcciones_gamma',
            'log': 'transformaciones_logaritmicas',
            'ecualizacion': 'ecualizacion_histograma',
            'lineal': 'estiramiento_lineal',
            'no_lineal': 'estiramiento_no_lineal',
            'negativo': 'transformaciones_negativas'
        }
        
        self.nombres_tecnicas = {
            'gamma': 'Corrección Gamma',
            'log': 'Transformación Log',
            'ecualizacion': 'Ecualización',
            'lineal': 'Estir. Lineal',
            'no_lineal': 'Estir. No Lineal',
            'negativo': 'Negativo'
        }
    
    def encontrar_imagenes_procesadas(self, nombre_imagen):
        """
        Encuentra todas las versiones procesadas de una imagen
        
        Parámetros:
        -----------
        nombre_imagen : str
            Nombre base de la imagen (sin extensión)
        
        Retorna:
        --------
        dict : Diccionario con paths de imágenes procesadas por técnica
        """
        resultados = {}
        
        for key, carpeta in self.carpetas_tecnicas.items():
            carpeta_imagen = os.path.join(carpeta, nombre_imagen)
            
            if os.path.exists(carpeta_imagen):
                # Buscar imagen procesada (varios patrones posibles)
                patrones = [
                    'imagen_corregida*.png',
                    'imagen_transformada*.png',
                    'imagen_ecualizada*.png',
                    'imagen_estirada*.png',
                    'imagen_negativa*.png',
                    '*procesada*.png'
                ]
                
                for patron in patrones:
                    archivos = glob.glob(os.path.join(carpeta_imagen, patron))
                    if archivos:
                        resultados[key] = archivos[0]
                        break
        
        return resultados
    
    def leer_metricas(self, nombre_imagen):
        """
        Lee las métricas de todas las técnicas para una imagen
        
        Parámetros:
        -----------
        nombre_imagen : str
            Nombre base de la imagen
        
        Retorna:
        --------
        dict : Métricas por técnica
        """
        metricas = {}
        
        for key, carpeta in self.carpetas_tecnicas.items():
            carpeta_imagen = os.path.join(carpeta, nombre_imagen)
            
            if os.path.exists(carpeta_imagen):
                # Buscar archivo de métricas
                archivos_metricas = glob.glob(os.path.join(carpeta_imagen, 'metricas*.txt'))
                
                if archivos_metricas:
                    metricas[key] = self._parsear_metricas(archivos_metricas[0])
        
        return metricas
    
    def _parsear_metricas(self, archivo_path):
        """Parsea un archivo de métricas y extrae valores clave"""
        metricas_dict = {}
        
        try:
            with open(archivo_path, 'r', encoding='utf-8') as f:
                contenido = f.read()
                
                # Buscar SSIM
                if 'SSIM:' in contenido:
                    for linea in contenido.split('\n'):
                        if 'SSIM:' in linea and '=' not in linea.split('SSIM:')[0]:
                            try:
                                valor = linea.split('SSIM:')[1].split()[0]
                                metricas_dict['ssim'] = float(valor)
                            except:
                                pass
                
                # Buscar SNR
                if 'SNR:' in contenido:
                    for linea in contenido.split('\n'):
                        if 'SNR:' in linea and 'dB' in linea:
                            try:
                                valor = linea.split('SNR:')[1].split('dB')[0].strip()
                                metricas_dict['snr'] = float(valor)
                            except:
                                pass
                
                # Buscar Entropía procesada
                if 'Entropía' in contenido or 'Entropy' in contenido:
                    lineas = contenido.split('\n')
                    for i, linea in enumerate(lineas):
                        if 'Procesada:' in linea or 'Processed:' in linea:
                            try:
                                valor = linea.split(':')[1].strip().split()[0]
                                metricas_dict['entropy'] = float(valor)
                            except:
                                pass
        
        except Exception as e:
            print(f"  ⚠️  Error al leer {archivo_path}: {e}")
        
        return metricas_dict
    
    def generar_comparacion_completa(self, nombre_imagen, output_path=None):
        """
        Genera una visualización comparativa de todas las técnicas
        
        Parámetros:
        -----------
        nombre_imagen : str
            Nombre de la imagen a comparar
        output_path : str, opcional
            Ruta donde guardar la comparación
        """
        print(f"\n{'='*70}")
        print(f"Generando comparación para: {nombre_imagen}")
        print(f"{'='*70}\n")
        
        # Encontrar imágenes procesadas
        imagenes = self.encontrar_imagenes_procesadas(nombre_imagen)
        
        if not imagenes:
            print(f"⚠️  No se encontraron imágenes procesadas para '{nombre_imagen}'")
            return
        
        # Leer métricas
        metricas = self.leer_metricas(nombre_imagen)
        
        # Cargar imagen original
        img_original_path = os.path.join('imagenes_seleccionadas', f"{nombre_imagen}.png")
        if not os.path.exists(img_original_path):
            print(f"⚠️  No se encontró la imagen original: {img_original_path}")
            return
        
        img_original = np.array(Image.open(img_original_path).convert('L'))
        
        # Crear figura grande
        n_tecnicas = len(imagenes)
        n_cols = 3
        n_rows = (n_tecnicas + 2) // n_cols + 1  # +1 para la fila original
        
        fig = plt.figure(figsize=(18, 5 * n_rows))
        
        # Mostrar imagen original
        ax = plt.subplot(n_rows, n_cols, 1)
        ax.imshow(img_original, cmap='gray', vmin=0, vmax=255)
        ax.set_title('IMAGEN ORIGINAL', fontsize=14, fontweight='bold', 
                     bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.7))
        ax.axis('off')
        
        # Añadir información de la original
        ax_info = plt.subplot(n_rows, n_cols, 2)
        ax_info.axis('off')
        
        info_text = f"""
        INFORMACIÓN ORIGINAL
        {'='*30}
        
        Nombre: {nombre_imagen}
        
        Dimensiones: {img_original.shape}
        
        Rango: [{img_original.min()}, {img_original.max()}]
        
        Media: {img_original.mean():.2f}
        
        Desv. Std: {img_original.std():.2f}
        
        Técnicas aplicadas: {len(imagenes)}
        """
        
        ax_info.text(0.1, 0.5, info_text, fontsize=11, family='monospace',
                     verticalalignment='center',
                     bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        
        # Mostrar cada técnica procesada
        for idx, (key, img_path) in enumerate(imagenes.items(), start=3):
            img_proc = np.array(Image.open(img_path).convert('L'))
            
            ax = plt.subplot(n_rows, n_cols, idx)
            ax.imshow(img_proc, cmap='gray', vmin=0, vmax=255)
            
            # Título con nombre de técnica
            titulo = self.nombres_tecnicas.get(key, key.upper())
            ax.set_title(titulo, fontsize=12, fontweight='bold')
            ax.axis('off')
            
            # Añadir métricas si existen
            if key in metricas and metricas[key]:
                m = metricas[key]
                texto_metricas = []
                
                if 'ssim' in m:
                    texto_metricas.append(f"SSIM: {m['ssim']:.4f}")
                if 'snr' in m:
                    texto_metricas.append(f"SNR: {m['snr']:.2f} dB")
                if 'entropy' in m:
                    texto_metricas.append(f"Entropía: {m['entropy']:.4f}")
                
                if texto_metricas:
                    ax.text(0.5, -0.05, '\n'.join(texto_metricas), 
                           transform=ax.transAxes,
                           fontsize=9, ha='center', va='top',
                           bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.3))
        
        plt.suptitle(f'Comparación de Técnicas de Procesamiento - {nombre_imagen}',
                    fontsize=16, fontweight='bold', y=0.98)
        
        plt.tight_layout(rect=[0, 0, 1, 0.97])
        
        # Guardar
        if output_path is None:
            output_dir = 'comparaciones_tecnicas'
            os.makedirs(output_dir, exist_ok=True)
            output_path = os.path.join(output_dir, f'comparacion_{nombre_imagen}.png')
        
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        print(f"✅ Comparación guardada: {output_path}")
        
        plt.close()
    
    def generar_ranking_metricas(self, nombre_imagen):
        """Genera un ranking de técnicas según métricas de calidad"""
        metricas = self.leer_metricas(nombre_imagen)
        
        if not metricas:
            print(f"⚠️  No se encontraron métricas para '{nombre_imagen}'")
            return
        
        print(f"\n{'='*70}")
        print(f"RANKING DE TÉCNICAS - {nombre_imagen}")
        print(f"{'='*70}\n")
        
        # Ranking por SSIM
        if any('ssim' in m for m in metricas.values()):
            print("🏆 RANKING POR SSIM (Similaridad Estructural):\n")
            ssim_list = [(k, m.get('ssim', 0)) for k, m in metricas.items() if 'ssim' in m]
            ssim_list.sort(key=lambda x: x[1], reverse=True)
            
            for i, (key, valor) in enumerate(ssim_list, 1):
                medalla = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else "  "
                print(f"  {medalla} {i}. {self.nombres_tecnicas[key]:<20} SSIM: {valor:.4f}")
            print()
        
        # Ranking por SNR
        if any('snr' in m for m in metricas.values()):
            print("📊 RANKING POR SNR (Relación Señal-Ruido):\n")
            snr_list = [(k, m.get('snr', -999)) for k, m in metricas.items() if 'snr' in m]
            snr_list.sort(key=lambda x: x[1], reverse=True)
            
            for i, (key, valor) in enumerate(snr_list, 1):
                medalla = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else "  "
                print(f"  {medalla} {i}. {self.nombres_tecnicas[key]:<20} SNR: {valor:>7.2f} dB")
            print()
        
        print(f"{'='*70}\n")


def main():
    """Función principal"""
    print("=" * 70)
    print(" " * 15 + "VISUALIZADOR COMPARATIVO DE RESULTADOS")
    print("=" * 70 + "\n")
    
    visualizador = VisualizadorComparativo()
    
    # Buscar imágenes en imagenes_seleccionadas
    imagenes_dir = 'imagenes_seleccionadas'
    
    if not os.path.exists(imagenes_dir):
        print(f"❌ No se encontró la carpeta '{imagenes_dir}'")
        return
    
    imagenes = glob.glob(os.path.join(imagenes_dir, '*.png'))
    
    if not imagenes:
        print(f"❌ No hay imágenes en '{imagenes_dir}'")
        return
    
    print(f"📂 Encontradas {len(imagenes)} imagen(es)\n")
    
    # Procesar cada imagen
    for img_path in imagenes:
        nombre_imagen = os.path.splitext(os.path.basename(img_path))[0]
        
        # Generar comparación visual
        visualizador.generar_comparacion_completa(nombre_imagen)
        
        # Generar ranking
        visualizador.generar_ranking_metricas(nombre_imagen)
    
    print("\n" + "=" * 70)
    print("✅ PROCESO COMPLETADO")
    print(f"   Comparaciones guardadas en: comparaciones_tecnicas/")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
