"""
Generador de Insumos para Paper Académico
==========================================

Procesa las 4 imágenes especificadas aplicando las 6 técnicas del Tema 6
y genera todos los materiales necesarios para el paper:

- Imágenes procesadas (PNG, resolución original)
- Mosaicos comparativos (Original vs todas las técnicas)
- Histogramas individuales (PNG)
- Tabla resumen_resultados.csv
- Archivo run_metadata.json

Imágenes: 3219.png, 5013.png, 2157.png, 3706.png
Técnicas: estiramiento lineal, estiramiento no lineal, corrección gamma,
          transformación logarítmica, negativo, ecualización del histograma
"""

import os
import sys
import json
import csv
from datetime import datetime
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from skimage import io, exposure
from skimage.metrics import structural_similarity as ssim
import warnings
warnings.filterwarnings('ignore')

# Ajustar path para importar módulos
sys.path.insert(0, str(Path(__file__).parent.parent))


class GeneradorInsumosPaper:
    """Clase para generar todos los insumos del paper académico"""
    
    def __init__(self):
        self.directorio_raiz = Path(__file__).parent.parent
        self.directorio_imagenes = self.directorio_raiz / "imagenes_seleccionadas"
        self.directorio_salida = self.directorio_raiz / "PAPER_INSUMOS"
        
        # Imágenes específicas para el paper
        self.imagenes_paper = ["3219.png", "5013.png", "2157.png", "3706.png"]
        
        # Técnicas del Tema 6 con sus parámetros
        self.tecnicas = [
            {
                'nombre': 'Estiramiento Lineal',
                'codigo': 'estiramiento_lineal',
                'funcion': self.aplicar_estiramiento_lineal,
                'parametros': {'min_out': 0, 'max_out': 255}
            },
            {
                'nombre': 'Estiramiento No Lineal',
                'codigo': 'estiramiento_no_lineal',
                'funcion': self.aplicar_estiramiento_no_lineal,
                'parametros': {'k': 10, 'x0': 0.5}
            },
            {
                'nombre': 'Corrección Gamma',
                'codigo': 'correccion_gamma',
                'funcion': self.aplicar_correccion_gamma,
                'parametros': {'gamma': 0.3}
            },
            {
                'nombre': 'Transformación Logarítmica',
                'codigo': 'transformacion_log',
                'funcion': self.aplicar_transformacion_log,
                'parametros': {'c': 1.0}
            },
            {
                'nombre': 'Negativo',
                'codigo': 'negativo',
                'funcion': self.aplicar_negativo,
                'parametros': {}
            },
            {
                'nombre': 'Ecualización Histograma',
                'codigo': 'ecualizacion_histograma',
                'funcion': self.aplicar_ecualizacion,
                'parametros': {}
            }
        ]
        
        self.resultados = []
        self.metadata = {
            'fecha_ejecucion': datetime.now().isoformat(),
            'imagenes_procesadas': [],
            'tecnicas_aplicadas': [],
            'estructura_salida': {}
        }
    
    def crear_estructura_carpetas(self):
        """Crea la estructura de carpetas para el paper"""
        print("\nCreando estructura de carpetas...")
        
        # Carpeta principal
        self.directorio_salida.mkdir(exist_ok=True)
        
        # Subcarpetas
        carpetas = {
            'originales': self.directorio_salida / "01_originales",
            'procesadas': self.directorio_salida / "02_imagenes_procesadas",
            'mosaicos': self.directorio_salida / "03_mosaicos_comparativos",
            'histogramas': self.directorio_salida / "04_histogramas",
            'tablas': self.directorio_salida / "05_tablas_datos"
        }
        
        for nombre, path in carpetas.items():
            path.mkdir(exist_ok=True)
            self.metadata['estructura_salida'][nombre] = str(path.relative_to(self.directorio_raiz))
        
        # Subcarpetas por imagen en procesadas e histogramas
        for img_name in self.imagenes_paper:
            img_id = img_name.replace('.png', '')
            (carpetas['procesadas'] / img_id).mkdir(exist_ok=True)
            (carpetas['histogramas'] / img_id).mkdir(exist_ok=True)
        
        print(f"[OK] Estructura creada en: {self.directorio_salida.name}/")
        return carpetas
    
    # ==================== TÉCNICAS DE PROCESAMIENTO ====================
    
    def aplicar_estiramiento_lineal(self, imagen, params):
        """Estiramiento lineal de contraste"""
        img_norm = imagen.astype(np.float32) / 255.0
        img_min, img_max = img_norm.min(), img_norm.max()
        
        if img_max - img_min > 0:
            img_estirada = (img_norm - img_min) / (img_max - img_min)
        else:
            img_estirada = img_norm
        
        return (img_estirada * 255).astype(np.uint8)
    
    def aplicar_estiramiento_no_lineal(self, imagen, params):
        """Estiramiento no lineal con función sigmoide"""
        img_norm = imagen.astype(np.float32) / 255.0
        k = params['k']
        x0 = params['x0']
        
        img_sigmoide = 1 / (1 + np.exp(-k * (img_norm - x0)))
        
        # Normalizar al rango [0, 1]
        img_min, img_max = img_sigmoide.min(), img_sigmoide.max()
        if img_max - img_min > 0:
            img_sigmoide = (img_sigmoide - img_min) / (img_max - img_min)
        
        return (img_sigmoide * 255).astype(np.uint8)
    
    def aplicar_correccion_gamma(self, imagen, params):
        """Corrección gamma"""
        img_norm = imagen.astype(np.float32) / 255.0
        gamma = params['gamma']
        
        img_gamma = np.power(img_norm, gamma)
        
        return (img_gamma * 255).astype(np.uint8)
    
    def aplicar_transformacion_log(self, imagen, params):
        """Transformación logarítmica"""
        # Convertir a escala de grises
        if len(imagen.shape) == 3:
            img_gray = np.mean(imagen, axis=2)
        else:
            img_gray = imagen
        
        img_norm = img_gray.astype(np.float32) / 255.0
        c = params['c']
        
        img_log = c * np.log1p(img_norm)
        
        # Normalizar
        img_min, img_max = img_log.min(), img_log.max()
        if img_max - img_min > 0:
            img_log = (img_log - img_min) / (img_max - img_min)
        
        resultado = (img_log * 255).astype(np.uint8)
        
        # Convertir de vuelta a RGB si era color
        if len(imagen.shape) == 3:
            resultado = np.stack([resultado] * 3, axis=-1)
        
        return resultado
    
    def aplicar_negativo(self, imagen, params):
        """Transformación negativa"""
        return 255 - imagen
    
    def aplicar_ecualizacion(self, imagen, params):
        """Ecualización del histograma"""
        # Convertir a escala de grises
        if len(imagen.shape) == 3:
            img_gray = np.mean(imagen, axis=2).astype(np.uint8)
        else:
            img_gray = imagen
        
        img_ecualizada = exposure.equalize_hist(img_gray)
        resultado = (img_ecualizada * 255).astype(np.uint8)
        
        # Convertir de vuelta a RGB si era color
        if len(imagen.shape) == 3:
            resultado = np.stack([resultado] * 3, axis=-1)
        
        return resultado
    
    # ==================== GENERACIÓN DE VISUALIZACIONES ====================
    
    def generar_histograma(self, imagen, titulo, ruta_salida):
        """Genera y guarda el histograma de una imagen"""
        fig, ax = plt.subplots(figsize=(8, 5))
        
        if len(imagen.shape) == 3:
            # Imagen RGB
            colores = ['red', 'green', 'blue']
            nombres = ['Rojo', 'Verde', 'Azul']
            for i, (color, nombre) in enumerate(zip(colores, nombres)):
                hist, bins = np.histogram(imagen[:,:,i].flatten(), bins=256, range=[0, 256])
                ax.plot(bins[:-1], hist, color=color, alpha=0.7, label=nombre, linewidth=1.5)
            ax.legend()
        else:
            # Imagen en escala de grises
            hist, bins = np.histogram(imagen.flatten(), bins=256, range=[0, 256])
            ax.plot(bins[:-1], hist, color='black', linewidth=1.5)
        
        ax.set_xlabel('Intensidad de píxel', fontsize=11)
        ax.set_ylabel('Frecuencia', fontsize=11)
        ax.set_title(titulo, fontsize=12, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.set_xlim([0, 255])
        
        plt.tight_layout()
        plt.savefig(ruta_salida, dpi=300, bbox_inches='tight')
        plt.close()
    
    def crear_mosaico_comparativo(self, img_original, img_nombre, carpeta_salida):
        """Crea un mosaico comparativo con original y todas las técnicas"""
        print(f"  Generando mosaico comparativo...")
        
        # Configuración del mosaico (2 filas × 4 columnas)
        fig = plt.figure(figsize=(20, 10))
        gs = gridspec.GridSpec(2, 4, figure=fig, hspace=0.3, wspace=0.3)
        
        # Título principal
        fig.suptitle(f'Comparativa de Técnicas - Imagen {img_nombre}', 
                     fontsize=18, fontweight='bold', y=0.98)
        
        # Primera posición: Original
        ax = fig.add_subplot(gs[0, 0])
        ax.imshow(img_original, cmap='gray' if len(img_original.shape) == 2 else None)
        ax.set_title('Original', fontsize=14, fontweight='bold')
        ax.axis('off')
        
        # Aplicar y mostrar cada técnica
        posiciones = [(0,1), (0,2), (0,3), (1,0), (1,1), (1,2)]
        
        for i, (tecnica, pos) in enumerate(zip(self.tecnicas, posiciones)):
            img_procesada = tecnica['funcion'](img_original.copy(), tecnica['parametros'])
            
            ax = fig.add_subplot(gs[pos[0], pos[1]])
            ax.imshow(img_procesada, cmap='gray' if len(img_procesada.shape) == 2 else None)
            ax.set_title(tecnica['nombre'], fontsize=12, fontweight='bold')
            ax.axis('off')
            
            # Calcular y mostrar SSIM
            if img_original.shape == img_procesada.shape:
                min_dim = min(img_original.shape[0], img_original.shape[1])
                win_size = min(7, min_dim if min_dim % 2 == 1 else min_dim - 1)
                
                if len(img_original.shape) == 3 and len(img_procesada.shape) == 3:
                    ssim_val = ssim(img_original, img_procesada, 
                                   win_size=win_size, channel_axis=2)
                else:
                    # Convertir a 2D si es necesario
                    orig_2d = img_original if len(img_original.shape) == 2 else np.mean(img_original, axis=2)
                    proc_2d = img_procesada if len(img_procesada.shape) == 2 else np.mean(img_procesada, axis=2)
                    ssim_val = ssim(orig_2d, proc_2d, win_size=win_size)
                
                ax.text(0.5, -0.1, f'SSIM: {ssim_val:.4f}', 
                       transform=ax.transAxes, ha='center', fontsize=10,
                       bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        
        # Información adicional en la última celda
        ax = fig.add_subplot(gs[1, 3])
        ax.axis('off')
        info_text = f"""
Información del Procesamiento

Imagen: {img_nombre}
Resolución: {img_original.shape[1]}×{img_original.shape[0]}
Canales: {"RGB" if len(img_original.shape) == 3 else "Escala de Grises"}

Técnicas Aplicadas: {len(self.tecnicas)}

Fecha: {datetime.now().strftime('%Y-%m-%d')}

SSIM: Structural Similarity Index
Rango: [0, 1]
Óptimo: > 0.80
"""
        ax.text(0.1, 0.5, info_text, fontsize=10, verticalalignment='center',
               family='monospace', bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.3))
        
        # Guardar mosaico
        img_id = img_nombre.replace('.png', '')
        ruta_mosaico = carpeta_salida / f"mosaico_comparativo_{img_id}.png"
        plt.savefig(ruta_mosaico, dpi=300, bbox_inches='tight', facecolor='white')
        plt.close()
        
        print(f"  [OK] Mosaico guardado: {ruta_mosaico.name}")
        return str(ruta_mosaico.relative_to(self.directorio_raiz))
    
    # ==================== PROCESAMIENTO PRINCIPAL ====================
    
    def procesar_imagen(self, img_nombre, carpetas):
        """Procesa una imagen con todas las técnicas"""
        img_id = img_nombre.replace('.png', '')
        print(f"\n{'='*80}")
        print(f"Procesando: {img_nombre}")
        print(f"{'='*80}")
        
        # Cargar imagen original
        ruta_original = self.directorio_imagenes / img_nombre
        if not ruta_original.exists():
            print(f"[ERROR] No se encontró: {img_nombre}")
            return
        
        img_original = np.array(Image.open(ruta_original))
        print(f"  Dimensiones: {img_original.shape}")
        
        # 1. Guardar copia de la original
        ruta_original_copia = carpetas['originales'] / img_nombre
        Image.fromarray(img_original).save(ruta_original_copia)
        print(f"  [OK] Original copiada")
        
        # 2. Generar histograma de la original
        ruta_hist_original = carpetas['histogramas'] / img_id / f"histograma_original_{img_id}.png"
        self.generar_histograma(img_original, f"Histograma Original - {img_id}", ruta_hist_original)
        print(f"  [OK] Histograma original generado")
        
        # 3. Procesar con cada técnica
        for tecnica in self.tecnicas:
            print(f"\n  Aplicando: {tecnica['nombre']}...")
            
            # Aplicar técnica
            img_procesada = tecnica['funcion'](img_original.copy(), tecnica['parametros'])
            
            # Guardar imagen procesada
            nombre_salida = f"{img_id}_{tecnica['codigo']}.png"
            ruta_procesada = carpetas['procesadas'] / img_id / nombre_salida
            Image.fromarray(img_procesada).save(ruta_procesada)
            
            # Generar histograma de la procesada
            nombre_hist = f"histograma_{img_id}_{tecnica['codigo']}.png"
            ruta_hist = carpetas['histogramas'] / img_id / nombre_hist
            self.generar_histograma(img_procesada, 
                                   f"Histograma {tecnica['nombre']} - {img_id}", 
                                   ruta_hist)
            
            # Registrar en resultados
            resultado = {
                'imagen': img_nombre,
                'tecnica': tecnica['nombre'],
                'parametros': json.dumps(tecnica['parametros']),
                'ruta_salida': str(ruta_procesada.relative_to(self.directorio_raiz)),
                'ruta_histograma': str(ruta_hist.relative_to(self.directorio_raiz))
            }
            self.resultados.append(resultado)
            
            print(f"    [OK] {nombre_salida}")
        
        # 4. Crear mosaico comparativo
        ruta_mosaico = self.crear_mosaico_comparativo(img_original, img_nombre, carpetas['mosaicos'])
        
        # Agregar a metadata
        self.metadata['imagenes_procesadas'].append({
            'nombre': img_nombre,
            'id': img_id,
            'shape': list(img_original.shape),
            'mosaico': ruta_mosaico
        })
    
    def generar_csv_resultados(self, carpeta_tablas):
        """Genera el archivo CSV con resumen de resultados"""
        print(f"\n{'='*80}")
        print("Generando tabla CSV de resultados...")
        print(f"{'='*80}")
        
        ruta_csv = carpeta_tablas / "resumen_resultados.csv"
        
        with open(ruta_csv, 'w', newline='', encoding='utf-8') as f:
            campos = ['imagen', 'tecnica', 'parametros', 'ruta_salida', 'ruta_histograma']
            writer = csv.DictWriter(f, fieldnames=campos)
            
            writer.writeheader()
            writer.writerows(self.resultados)
        
        print(f"[OK] CSV generado: {ruta_csv.name}")
        print(f"  Total de filas: {len(self.resultados)}")
        
        self.metadata['estructura_salida']['csv_resultados'] = str(ruta_csv.relative_to(self.directorio_raiz))
    
    def generar_metadata_json(self, carpeta_tablas):
        """Genera el archivo JSON con metadata de ejecución"""
        print(f"\nGenerando metadata JSON...")
        
        # Completar metadata
        self.metadata['tecnicas_aplicadas'] = [
            {
                'nombre': t['nombre'],
                'codigo': t['codigo'],
                'parametros': t['parametros']
            }
            for t in self.tecnicas
        ]
        
        self.metadata['estadisticas'] = {
            'total_imagenes': len(self.imagenes_paper),
            'total_tecnicas': len(self.tecnicas),
            'total_procesamientos': len(self.imagenes_paper) * len(self.tecnicas),
            'archivos_generados': {
                'imagenes_procesadas': len(self.imagenes_paper) * len(self.tecnicas),
                'histogramas': len(self.imagenes_paper) * (len(self.tecnicas) + 1),
                'mosaicos': len(self.imagenes_paper),
                'csv': 1,
                'json': 1
            }
        }
        
        ruta_json = carpeta_tablas / "run_metadata.json"
        
        with open(ruta_json, 'w', encoding='utf-8') as f:
            json.dump(self.metadata, f, indent=2, ensure_ascii=False)
        
        print(f"[OK] Metadata generada: {ruta_json.name}")
        
        self.metadata['estructura_salida']['json_metadata'] = str(ruta_json.relative_to(self.directorio_raiz))
    
    def generar_resumen_latex(self, carpeta_tablas):
        """Genera un archivo .tex con código LaTeX para incluir las figuras"""
        print(f"\nGenerando código LaTeX...")
        
        ruta_tex = carpeta_tablas / "figuras_paper.tex"
        
        with open(ruta_tex, 'w', encoding='utf-8') as f:
            f.write("% Código LaTeX para incluir figuras en Overleaf\n")
            f.write("% Generado automáticamente\n\n")
            
            for img_data in self.metadata['imagenes_procesadas']:
                img_id = img_data['id']
                f.write(f"% ========== Imagen {img_id} ==========\n\n")
                
                f.write("\\begin{figure}[htbp]\n")
                f.write("  \\centering\n")
                f.write(f"  \\includegraphics[width=\\textwidth]{{{img_data['mosaico']}}}\n")
                f.write(f"  \\caption{{Comparativa de técnicas de procesamiento aplicadas a la imagen {img_id}.}}\n")
                f.write(f"  \\label{{fig:mosaico_{img_id}}}\n")
                f.write("\\end{figure}\n\n")
            
            # Tabla resumen
            f.write("% ========== Tabla Resumen ==========\n\n")
            f.write("\\begin{table}[htbp]\n")
            f.write("  \\centering\n")
            f.write("  \\caption{Técnicas de procesamiento aplicadas}\n")
            f.write("  \\label{tab:tecnicas}\n")
            f.write("  \\begin{tabular}{llp{6cm}}\n")
            f.write("    \\hline\n")
            f.write("    \\textbf{Técnica} & \\textbf{Código} & \\textbf{Parámetros} \\\\\n")
            f.write("    \\hline\n")
            
            for tec in self.metadata['tecnicas_aplicadas']:
                params_str = ', '.join([f"{k}={v}" for k, v in tec['parametros'].items()]) if tec['parametros'] else 'N/A'
                f.write(f"    {tec['nombre']} & \\texttt{{{tec['codigo']}}} & {params_str} \\\\\n")
            
            f.write("    \\hline\n")
            f.write("  \\end{tabular}\n")
            f.write("\\end{table}\n")
        
        print(f"[OK] LaTeX generado: {ruta_tex.name}")
    
    def ejecutar(self):
        """Ejecuta todo el proceso de generación de insumos"""
        print("\n" + "="*80)
        print(" "*15 + "GENERADOR DE INSUMOS PARA PAPER ACADÉMICO")
        print(" "*20 + "Tema 6 - Técnicas de Procesamiento")
        print("="*80)
        print(f"\nFecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Imágenes: {', '.join(self.imagenes_paper)}")
        print(f"Técnicas: {len(self.tecnicas)}")
        print("="*80)
        
        # 1. Crear estructura
        carpetas = self.crear_estructura_carpetas()
        
        # 2. Verificar imágenes
        print(f"\nVerificando imágenes...")
        imagenes_encontradas = []
        for img in self.imagenes_paper:
            if (self.directorio_imagenes / img).exists():
                imagenes_encontradas.append(img)
                print(f"  [OK] {img}")
            else:
                print(f"  [X] {img} - NO ENCONTRADA")
        
        if not imagenes_encontradas:
            print("\n[ERROR] No se encontraron imágenes para procesar")
            return False
        
        # 3. Procesar cada imagen
        for img_nombre in imagenes_encontradas:
            self.procesar_imagen(img_nombre, carpetas)
        
        # 4. Generar CSV
        self.generar_csv_resultados(carpetas['tablas'])
        
        # 5. Generar JSON
        self.generar_metadata_json(carpetas['tablas'])
        
        # 6. Generar LaTeX
        self.generar_resumen_latex(carpetas['tablas'])
        
        # 7. Resumen final
        print(f"\n{'='*80}")
        print(" "*20 + "GENERACIÓN COMPLETADA")
        print(f"{'='*80}\n")
        
        print("ESTADÍSTICAS:")
        print(f"  - Imágenes procesadas: {len(imagenes_encontradas)}")
        print(f"  - Técnicas aplicadas: {len(self.tecnicas)}")
        print(f"  - Total procesamientos: {len(self.resultados)}")
        print(f"  - Mosaicos generados: {len(imagenes_encontradas)}")
        print(f"  - Histogramas generados: {len(imagenes_encontradas) * (len(self.tecnicas) + 1)}")
        
        print(f"\nARCHIVOS GENERADOS:")
        print(f"  - CSV: resumen_resultados.csv")
        print(f"  - JSON: run_metadata.json")
        print(f"  - LaTeX: figuras_paper.tex")
        
        print(f"\nUBICACIÓN:")
        print(f"  {self.directorio_salida}/")
        print(f"    ├── 01_originales/")
        print(f"    ├── 02_imagenes_procesadas/")
        print(f"    ├── 03_mosaicos_comparativos/")
        print(f"    ├── 04_histogramas/")
        print(f"    └── 05_tablas_datos/")
        
        print(f"\n{'='*80}")
        print("Para incluir en Overleaf:")
        print("  1. Subir todo el contenido de PAPER_INSUMOS/")
        print("  2. Usar el código de figuras_paper.tex")
        print("  3. Consultar resumen_resultados.csv para referencias")
        print(f"{'='*80}\n")
        
        return True


def main():
    """Función principal"""
    try:
        generador = GeneradorInsumosPaper()
        exito = generador.ejecutar()
        sys.exit(0 if exito else 1)
        
    except KeyboardInterrupt:
        print("\n\n[ADVERTENCIA] Proceso interrumpido por el usuario")
        sys.exit(1)
        
    except Exception as e:
        print(f"\n[ERROR CRÍTICO] {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
