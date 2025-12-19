"""
Script de Procesamiento Completo de Imágenes
=============================================

Ejecuta todas las 6 técnicas de procesamiento de imágenes:
1. Corrección Gamma
2. Transformación Logarítmica  
3. Ecualización de Histograma
4. Estiramiento Lineal
5. Estiramiento No Lineal (Sigmoide)
6. Transformación Negativa

Lee las imágenes de imagenes_seleccionadas/ y genera:
- Imágenes procesadas
- Gráficas comparativas
- Métricas de calidad
- Resumen consolidado
"""

import os
import sys
import time
from datetime import datetime
import subprocess
from pathlib import Path
import shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import matplotlib.pyplot as plt
import matplotlib.patches as patches

# Ajustar el path para importar desde la raíz del proyecto
sys.path.insert(0, str(Path(__file__).parent.parent))


class ProcesadorCompleto:
    """Clase para ejecutar todas las técnicas de procesamiento"""
    
    def __init__(self):
        self.directorio_raiz = Path(__file__).parent.parent
        self.directorio_imagenes = self.directorio_raiz / "imagenes_seleccionadas"
        self.directorio_scripts = self.directorio_raiz / "scripts"
        
        # Definir las técnicas en orden de ejecución
        self.tecnicas = [
            {
                'nombre': 'Corrección Gamma',
                'script': 'correccion_gamma.py',
                'carpeta_salida': 'correcciones_gamma',
                'descripcion': 'Ajuste de brillo mediante s = c·r^γ'
            },
            {
                'nombre': 'Transformación Logarítmica',
                'script': 'transformacion_log.py',
                'carpeta_salida': 'transformaciones_logaritmicas',
                'descripcion': 'Compresión de rango dinámico s = c·log(1+r)'
            },
            {
                'nombre': 'Ecualización de Histograma',
                'script': 'ecualizacion_histograma.py',
                'carpeta_salida': 'ecualizacion_histograma',
                'descripcion': 'Redistribución de intensidades mediante CDF'
            },
            {
                'nombre': 'Estiramiento Lineal',
                'script': 'estiramiento_lineal.py',
                'carpeta_salida': 'estiramiento_lineal',
                'descripcion': 'Normalización al rango completo [0,1]'
            },
            {
                'nombre': 'Estiramiento No Lineal',
                'script': 'estiramiento_no_lineal.py',
                'carpeta_salida': 'estiramiento_no_lineal',
                'descripcion': 'Función sigmoide para contraste selectivo'
            },
            {
                'nombre': 'Transformación Negativa',
                'script': 'transformacion_negativa.py',
                'carpeta_salida': 'transformaciones_negativas',
                'descripcion': 'Inversión de intensidades s = 255 - r'
            }
        ]
        
        self.tiempos_ejecucion = {}
        self.errores = []
        self.carpeta_resultados_finales = self.directorio_raiz / "RESULTADOS_FINALES"
    
    def mostrar_banner(self):
        """Muestra el banner inicial del sistema"""
        print("\n" + "=" * 80)
        print(" " * 15 + "SISTEMA DE PROCESAMIENTO COMPLETO DE IMAGENES")
        print(" " * 20 + "Vision Artificial - Master IA")
        print("=" * 80)
        print(f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 80 + "\n")
    
    def limpiar_resultados_anteriores(self):
        """Elimina carpetas de resultados de ejecuciones anteriores"""
        print("Limpiando resultados anteriores...\n")
        
        carpetas_a_limpiar = []
        
        # Agregar carpetas de técnicas
        for tecnica in self.tecnicas:
            carpeta = self.directorio_raiz / tecnica['carpeta_salida']
            if carpeta.exists():
                carpetas_a_limpiar.append(carpeta)
        
        # Agregar carpeta de resultados finales
        if self.carpeta_resultados_finales.exists():
            carpetas_a_limpiar.append(self.carpeta_resultados_finales)
        
        # Eliminar carpetas antiguas de transformacion_log si existe
        carpeta_log_antigua = self.directorio_raiz / "transformaciones_log"
        if carpeta_log_antigua.exists():
            carpetas_a_limpiar.append(carpeta_log_antigua)
        
        carpeta_negativa_antigua = self.directorio_raiz / "transformacion_negativa"
        if carpeta_negativa_antigua.exists():
            carpetas_a_limpiar.append(carpeta_negativa_antigua)
        
        if carpetas_a_limpiar:
            print(f"Se eliminaran {len(carpetas_a_limpiar)} carpeta(s) de resultados anteriores:")
            for carpeta in carpetas_a_limpiar:
                print(f"  - {carpeta.name}/")
            
            try:
                for carpeta in carpetas_a_limpiar:
                    shutil.rmtree(carpeta)
                print(f"\n[OK] {len(carpetas_a_limpiar)} carpeta(s) eliminada(s)\n")
            except Exception as e:
                print(f"\n[ADVERTENCIA] Error al limpiar: {e}\n")
        else:
            print("[OK] No hay resultados anteriores que limpiar\n")
    
    def verificar_prerequisitos(self):
        """Verifica que existan todos los archivos necesarios"""
        print("Verificando prerequisitos...\n")
        
        # Verificar directorio de imágenes
        if not self.directorio_imagenes.exists():
            print(f"[ERROR] No existe '{self.directorio_imagenes}'")
            print("   Ejecuta 'python utilidades/analizar_imagenes.py' primero")
            return False
        
        # Contar imágenes
        imagenes = list(self.directorio_imagenes.glob("*.png"))
        imagenes = [img for img in imagenes if 'visualizacion' not in img.name.lower()]
        
        if not imagenes:
            print(f"[ERROR] No hay imagenes PNG en '{self.directorio_imagenes}'")
            return False
        
        print(f"[OK] Encontradas {len(imagenes)} imagen(es):")
        for img in imagenes:
            size_mb = img.stat().st_size / (1024 * 1024)
            print(f"  - {img.name} ({size_mb:.2f} MB)")
        print()
        
        # Verificar scripts
        scripts_faltantes = []
        for tecnica in self.tecnicas:
            script_path = self.directorio_scripts / tecnica['script']
            if not script_path.exists():
                scripts_faltantes.append(tecnica['script'])
        
        if scripts_faltantes:
            print(f"[ERROR] Faltan {len(scripts_faltantes)} script(s):")
            for script in scripts_faltantes:
                print(f"  - {script}")
            return False
        
        print(f"[OK] Todos los {len(self.tecnicas)} scripts disponibles\n")
        return True
    
    def ejecutar_tecnica(self, tecnica, numero, total):
        """Ejecuta una técnica individual"""
        print("\n" + "=" * 80)
        print(f"FASE {numero}/{total}: {tecnica['nombre'].upper()}")
        print("=" * 80)
        print(f"Descripcion: {tecnica['descripcion']}")
        print(f"Script: {tecnica['script']}")
        print(f"Salida: {tecnica['carpeta_salida']}/")
        print("-" * 80 + "\n")
        
        script_path = self.directorio_scripts / tecnica['script']
        inicio = time.time()
        
        try:
            # Buscar el ejecutable de Python del entorno virtual
            python_exe = sys.executable
            venv_path = self.directorio_raiz / ".venv311"
            if venv_path.exists():
                venv_python = venv_path / "Scripts" / "python.exe"
                if venv_python.exists():
                    python_exe = str(venv_python)
            
            # Ejecutar el script desde el directorio raíz
            resultado = subprocess.run(
                [python_exe, str(script_path)],
                cwd=str(self.directorio_raiz),
                capture_output=False,
                text=True,
                timeout=300  # 5 minutos máximo por técnica
            )
            
            tiempo_ejecucion = time.time() - inicio
            self.tiempos_ejecucion[tecnica['nombre']] = tiempo_ejecucion
            
            if resultado.returncode != 0:
                print(f"\n[ADVERTENCIA] {tecnica['script']} termino con codigo {resultado.returncode}")
                self.errores.append({
                    'tecnica': tecnica['nombre'],
                    'codigo': resultado.returncode
                })
                return False
            
            print("\n" + "-" * 80)
            print(f"[OK] FASE {numero}/{total} COMPLETADA")
            print(f"  Tiempo: {tiempo_ejecucion:.2f} segundos")
            print(f"  Resultados: {tecnica['carpeta_salida']}/")
            print("-" * 80)
            
            return True
            
        except subprocess.TimeoutExpired:
            print(f"\n[ERROR] Timeout - Proceso demasiado largo")
            self.errores.append({
                'tecnica': tecnica['nombre'],
                'error': 'Timeout'
            })
            return False
            
        except Exception as e:
            print(f"\n[ERROR] durante {tecnica['nombre']}: {str(e)}")
            self.errores.append({
                'tecnica': tecnica['nombre'],
                'error': str(e)
            })
            return False
    
    def generar_resumen(self):
        """Genera un resumen consolidado de la ejecución"""
        print("\n" + "=" * 80)
        print(" " * 25 + "RESUMEN DE PROCESAMIENTO")
        print("=" * 80 + "\n")
        
        # Contar imágenes procesadas
        imagenes = list(self.directorio_imagenes.glob("*.png"))
        imagenes = [img for img in imagenes if 'visualizacion' not in img.name.lower()]
        
        print(f"ESTADISTICAS GENERALES:\n")
        print(f"  - Imagenes procesadas: {len(imagenes)}")
        print(f"  - Tecnicas aplicadas: {len(self.tecnicas)}")
        print(f"  - Total de procesamientos: {len(imagenes) * len(self.tecnicas)}")
        print(f"  - Errores encontrados: {len(self.errores)}")
        
        # Tiempos de ejecución
        if self.tiempos_ejecucion:
            print(f"\nTIEMPOS DE EJECUCION:\n")
            tiempo_total = sum(self.tiempos_ejecucion.values())
            
            for nombre, tiempo in self.tiempos_ejecucion.items():
                porcentaje = (tiempo / tiempo_total * 100) if tiempo_total > 0 else 0
                print(f"  - {nombre:<30} {tiempo:>6.2f}s ({porcentaje:>5.1f}%)")
            
            print(f"\n  {'TOTAL':<30} {tiempo_total:>6.2f}s (100.0%)")
        
        # Carpetas generadas
        print(f"\nCARPETAS DE RESULTADOS:\n")
        for tecnica in self.tecnicas:
            carpeta = self.directorio_raiz / tecnica['carpeta_salida']
            if carpeta.exists():
                subcarpetas = [d for d in carpeta.iterdir() if d.is_dir()]
                print(f"  [OK] {tecnica['carpeta_salida']:<35} {len(subcarpetas)} resultado(s)")
            else:
                print(f"  [X] {tecnica['carpeta_salida']:<35} No generada")
        
        # Errores
        if self.errores:
            print(f"\nERRORES DETECTADOS:\n")
            for i, error in enumerate(self.errores, 1):
                print(f"  {i}. {error['tecnica']}")
                if 'codigo' in error:
                    print(f"     Codigo de salida: {error['codigo']}")
                if 'error' in error:
                    print(f"     Error: {error['error']}")
        
        # Siguiente paso
        print(f"\nSIGUIENTES PASOS:\n")
        print(f"  1. Revisar las carpetas de resultados individuales")
        print(f"  2. Abrir las graficas de visualizacion (visualizacion_*.png)")
        print(f"  3. Comparar metricas en archivos metricas_*.txt")
        print(f"  4. Ejecutar comparador visual:")
        print(f"     python utilidades/visualizador_resultados.py")
        
        print("\n" + "=" * 80)
        
        # Guardar resumen en archivo
        self.guardar_resumen_archivo()
    
    def guardar_resumen_archivo(self):
        """Guarda el resumen en un archivo de texto"""
        resumen_path = self.directorio_raiz / "RESUMEN_PROCESAMIENTO.txt"
        
        try:
            with open(resumen_path, 'w', encoding='utf-8') as f:
                f.write("=" * 80 + "\n")
                f.write("RESUMEN DE PROCESAMIENTO COMPLETO\n")
                f.write("=" * 80 + "\n")
                f.write(f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("=" * 80 + "\n\n")
                
                # Imágenes procesadas
                imagenes = list(self.directorio_imagenes.glob("*.png"))
                imagenes = [img for img in imagenes if 'visualizacion' not in img.name.lower()]
                
                f.write("IMAGENES PROCESADAS:\n")
                f.write("-" * 80 + "\n")
                for img in imagenes:
                    f.write(f"  - {img.name}\n")
                f.write(f"\nTotal: {len(imagenes)} imagen(es)\n\n")
                
                # Técnicas aplicadas
                f.write("TECNICAS APLICADAS:\n")
                f.write("-" * 80 + "\n")
                for i, tecnica in enumerate(self.tecnicas, 1):
                    f.write(f"{i}. {tecnica['nombre']}\n")
                    f.write(f"   {tecnica['descripcion']}\n")
                    f.write(f"   Carpeta: {tecnica['carpeta_salida']}/\n\n")
                
                # Tiempos
                if self.tiempos_ejecucion:
                    f.write("TIEMPOS DE EJECUCION:\n")
                    f.write("-" * 80 + "\n")
                    tiempo_total = sum(self.tiempos_ejecucion.values())
                    for nombre, tiempo in self.tiempos_ejecucion.items():
                        f.write(f"  {nombre:<30} {tiempo:>6.2f}s\n")
                    f.write(f"\n  {'TOTAL':<30} {tiempo_total:>6.2f}s\n\n")
                
                # Errores
                if self.errores:
                    f.write("ERRORES:\n")
                    f.write("-" * 80 + "\n")
                    for error in self.errores:
                        error_msg = error.get('error', f"Codigo {error.get('codigo')}")
                        f.write(f"  - {error['tecnica']}: {error_msg}\n")
                    f.write("\n")
                
                f.write("=" * 80 + "\n")
            
            print(f"\nResumen guardado en: {resumen_path.name}")
            
        except Exception as e:
            print(f"\n[ADVERTENCIA] No se pudo guardar resumen: {e}")
    
    def crear_galeria_4_imagenes(self, tecnica_nombre, carpeta_salida):
        """Crea una imagen con las 4 imágenes procesadas juntas con información"""
        try:
            imagenes_procesadas = []
            nombres = []
            
            # Buscar las imágenes procesadas
            carpeta = self.directorio_raiz / carpeta_salida
            if not carpeta.exists():
                return
            
            # Obtener subcarpetas (una por imagen)
            subcarpetas = sorted([d for d in carpeta.iterdir() if d.is_dir()])
            
            if len(subcarpetas) != 4:
                print(f"  [ADVERTENCIA] {tecnica_nombre}: se encontraron {len(subcarpetas)} imagenes (esperadas 4)")
                return
            
            # Cargar las imágenes procesadas
            for subcarpeta in subcarpetas:
                # Buscar la imagen procesada (el primer PNG que no sea visualizacion)
                imagenes = [f for f in subcarpeta.glob("*.png") if 'visualizacion' not in f.name.lower()]
                if imagenes:
                    img = Image.open(imagenes[0])
                    # Redimensionar a tamaño más pequeño para la galería
                    img.thumbnail((540, 360), Image.Resampling.LANCZOS)
                    imagenes_procesadas.append(img)
                    nombres.append(subcarpeta.name)
            
            if len(imagenes_procesadas) != 4:
                return
            
            # Crear canvas para 2x2 grid
            ancho_total = 1080 + 100  # 2 imágenes de 540 + márgenes
            alto_total = 720 + 200  # 2 imágenes de 360 + márgenes + título
            
            canvas = Image.new('RGB', (ancho_total, alto_total), color='white')
            draw = ImageDraw.Draw(canvas)
            
            # Intentar cargar fuente, si no usar la por defecto
            try:
                font_titulo = ImageFont.truetype("arial.ttf", 28)
                font_label = ImageFont.truetype("arial.ttf", 16)
            except:
                font_titulo = ImageFont.load_default()
                font_label = ImageFont.load_default()
            
            # Título
            titulo = f"{tecnica_nombre} - 4 Imagenes Procesadas"
            bbox = draw.textbbox((0, 0), titulo, font=font_titulo)
            titulo_ancho = bbox[2] - bbox[0]
            draw.text(((ancho_total - titulo_ancho) // 2, 20), titulo, fill='black', font=font_titulo)
            
            # Colocar las 4 imágenes en grid 2x2
            posiciones = [
                (50, 80),           # Superior izquierda
                (590, 80),          # Superior derecha
                (50, 460),          # Inferior izquierda
                (590, 460)          # Inferior derecha
            ]
            
            for i, (img, nombre, pos) in enumerate(zip(imagenes_procesadas, nombres, posiciones)):
                # Pegar imagen
                canvas.paste(img, pos)
                
                # Dibujar borde
                draw.rectangle(
                    [pos, (pos[0] + img.width, pos[1] + img.height)],
                    outline='gray',
                    width=2
                )
                
                # Etiqueta con nombre
                label = f"{i+1}. {nombre.replace('imagen_', 'img_')}"
                label_bbox = draw.textbbox((0, 0), label, font=font_label)
                label_ancho = label_bbox[2] - label_bbox[0]
                label_x = pos[0] + (img.width - label_ancho) // 2
                label_y = pos[1] + img.height + 5
                
                # Fondo blanco para la etiqueta
                draw.rectangle(
                    [label_x - 5, label_y - 2, label_x + label_ancho + 5, label_y + 20],
                    fill='white',
                    outline='lightgray'
                )
                draw.text((label_x, label_y), label, fill='black', font=font_label)
            
            # Agregar timestamp
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            draw.text((10, alto_total - 25), f"Generado: {timestamp}", fill='gray', font=font_label)
            
            # Guardar en carpeta de resultados finales
            carpeta_tecnica = self.carpeta_resultados_finales / carpeta_salida
            carpeta_tecnica.mkdir(parents=True, exist_ok=True)
            
            salida = carpeta_tecnica / f"galeria_4_imagenes_{carpeta_salida}.png"
            canvas.save(salida, 'PNG', optimize=True)
            
            print(f"  [OK] Galeria creada: {salida.relative_to(self.directorio_raiz)}")
            
        except Exception as e:
            print(f"  [ERROR] al crear galeria para {tecnica_nombre}: {e}")
    
    def consolidar_resultados_finales(self):
        """Crea carpeta final con todas las imágenes resultantes organizadas"""
        print("\n" + "=" * 80)
        print(" " * 20 + "CONSOLIDANDO RESULTADOS FINALES")
        print("=" * 80 + "\n")
        
        # Crear carpeta principal
        self.carpeta_resultados_finales.mkdir(exist_ok=True)
        
        total_imagenes_copiadas = 0
        
        for tecnica in self.tecnicas:
            carpeta_origen = self.directorio_raiz / tecnica['carpeta_salida']
            
            # También buscar nombres alternativos
            if not carpeta_origen.exists():
                if tecnica['carpeta_salida'] == 'transformaciones_logaritmicas':
                    carpeta_origen = self.directorio_raiz / 'transformaciones_log'
                elif tecnica['carpeta_salida'] == 'transformaciones_negativas':
                    carpeta_origen = self.directorio_raiz / 'transformacion_negativa'
            
            if not carpeta_origen.exists():
                print(f"[ADVERTENCIA] No existe carpeta: {tecnica['carpeta_salida']}")
                continue
            
            print(f"Procesando: {tecnica['nombre']}")
            
            # Crear subcarpeta en resultados finales
            carpeta_destino = self.carpeta_resultados_finales / tecnica['carpeta_salida']
            carpeta_destino.mkdir(exist_ok=True)
            
            # Copiar todas las imágenes procesadas
            contador = 0
            for subcarpeta in carpeta_origen.iterdir():
                if subcarpeta.is_dir():
                    # Copiar toda la subcarpeta
                    destino_sub = carpeta_destino / subcarpeta.name
                    if destino_sub.exists():
                        shutil.rmtree(destino_sub)
                    shutil.copytree(subcarpeta, destino_sub)
                    contador += 1
            
            print(f"  - Copiadas {contador} carpeta(s) de resultados")
            total_imagenes_copiadas += contador
            
            # Crear galería de 4 imágenes
            print(f"  - Generando galeria...")
            self.crear_galeria_4_imagenes(tecnica['nombre'], tecnica['carpeta_salida'])
        
        # Crear índice visual HTML
        self.crear_indice_html()
        
        print(f"\n{'='*80}")
        print(f"[OK] RESULTADOS CONSOLIDADOS")
        print(f"  Carpeta: {self.carpeta_resultados_finales.name}/")
        print(f"  Total de conjuntos: {total_imagenes_copiadas}")
        print(f"  Galerias generadas: {len(self.tecnicas)}")
        print(f"{'='*80}\n")
    
    def crear_indice_html(self):
        """Crea un índice HTML para visualizar todos los resultados"""
        try:
            html_content = f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Resultados de Procesamiento - Vision Artificial</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            margin: 0;
            padding: 20px;
        }}
        .container {{
            max-width: 1400px;
            margin: 0 auto;
            background: white;
            border-radius: 15px;
            padding: 30px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
        }}
        h1 {{
            color: #2c3e50;
            text-align: center;
            margin-bottom: 10px;
            font-size: 2.5em;
        }}
        .subtitle {{
            text-align: center;
            color: #7f8c8d;
            margin-bottom: 30px;
        }}
        .timestamp {{
            text-align: center;
            color: #95a5a6;
            font-size: 0.9em;
            margin-bottom: 30px;
        }}
        .tecnica {{
            margin-bottom: 40px;
            border: 2px solid #ecf0f1;
            border-radius: 10px;
            padding: 20px;
            transition: all 0.3s;
        }}
        .tecnica:hover {{
            box-shadow: 0 5px 20px rgba(0,0,0,0.1);
            transform: translateY(-5px);
        }}
        .tecnica h2 {{
            color: #3498db;
            margin-top: 0;
            border-bottom: 3px solid #3498db;
            padding-bottom: 10px;
        }}
        .descripcion {{
            color: #555;
            font-style: italic;
            margin-bottom: 15px;
        }}
        .galeria {{
            text-align: center;
            margin: 20px 0;
        }}
        .galeria img {{
            max-width: 100%;
            border-radius: 8px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        }}
        .estadisticas {{
            background: #f8f9fa;
            border-radius: 8px;
            padding: 15px;
            margin-top: 20px;
        }}
        .estadisticas h3 {{
            margin-top: 0;
            color: #2c3e50;
        }}
        .stat-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-top: 15px;
        }}
        .stat-item {{
            background: white;
            padding: 15px;
            border-radius: 5px;
            border-left: 4px solid #3498db;
        }}
        .stat-label {{
            color: #7f8c8d;
            font-size: 0.9em;
        }}
        .stat-value {{
            color: #2c3e50;
            font-size: 1.5em;
            font-weight: bold;
        }}
        .footer {{
            text-align: center;
            margin-top: 40px;
            padding-top: 20px;
            border-top: 2px solid #ecf0f1;
            color: #95a5a6;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🖼️ Resultados de Procesamiento de Imágenes</h1>
        <div class="subtitle">Vision Artificial - Master IA</div>
        <div class="timestamp">Generado: {datetime.now().strftime('%d de %B de %Y a las %H:%M:%S')}</div>
        
        <div class="estadisticas">
            <h3>📊 Estadísticas Generales</h3>
            <div class="stat-grid">
                <div class="stat-item">
                    <div class="stat-label">Imágenes Procesadas</div>
                    <div class="stat-value">4</div>
                </div>
                <div class="stat-item">
                    <div class="stat-label">Técnicas Aplicadas</div>
                    <div class="stat-value">{len(self.tecnicas)}</div>
                </div>
                <div class="stat-item">
                    <div class="stat-label">Total Procesamientos</div>
                    <div class="stat-value">{4 * len(self.tecnicas)}</div>
                </div>
                <div class="stat-item">
                    <div class="stat-label">Tiempo Total</div>
                    <div class="stat-value">{sum(self.tiempos_ejecucion.values()):.1f}s</div>
                </div>
            </div>
        </div>
"""
            
            # Agregar cada técnica
            for tecnica in self.tecnicas:
                tiempo = self.tiempos_ejecucion.get(tecnica['nombre'], 0)
                galeria_path = f"{tecnica['carpeta_salida']}/galeria_4_imagenes_{tecnica['carpeta_salida']}.png"
                
                html_content += f"""
        <div class="tecnica">
            <h2>{tecnica['nombre']}</h2>
            <div class="descripcion">{tecnica['descripcion']}</div>
            <div class="galeria">
                <img src="{galeria_path}" alt="{tecnica['nombre']}">
            </div>
            <div style="text-align: right; color: #7f8c8d; font-size: 0.9em;">
                ⏱️ Tiempo de ejecución: {tiempo:.2f}s
            </div>
        </div>
"""
            
            html_content += """
        <div class="footer">
            <p>Sistema de Procesamiento Automático de Imágenes</p>
            <p>Desarrollado para el Master en IA - Vision Artificial</p>
        </div>
    </div>
</body>
</html>
"""
            
            # Guardar archivo HTML
            html_path = self.carpeta_resultados_finales / "indice.html"
            with open(html_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            print(f"  [OK] Indice HTML creado: {html_path.name}")
            print(f"       Abrelo en tu navegador para ver todos los resultados")
            
        except Exception as e:
            print(f"  [ADVERTENCIA] No se pudo crear indice HTML: {e}")
    
    def ejecutar(self):
        """Ejecuta el procesamiento completo"""
        inicio_total = time.time()
        
        # Banner inicial
        self.mostrar_banner()
        
        # Limpiar resultados anteriores
        self.limpiar_resultados_anteriores()
        
        # Verificar prerequisitos
        if not self.verificar_prerequisitos():
            print("\n[ERROR] No se puede continuar. Resuelve los errores anteriores.")
            return False
        
        # Confirmación
        print("=" * 80)
        print(f"Se ejecutaran {len(self.tecnicas)} tecnicas de procesamiento")
        print("Esto puede tomar varios minutos...")
        print("=" * 80)
        
        input("\nPresiona Enter para continuar o Ctrl+C para cancelar...")
        
        # Ejecutar cada técnica
        exitosas = 0
        for i, tecnica in enumerate(self.tecnicas, 1):
            if self.ejecutar_tecnica(tecnica, i, len(self.tecnicas)):
                exitosas += 1
            
            # Pausa breve entre técnicas
            if i < len(self.tecnicas):
                print("\nPausa de 1 segundo...\n")
                time.sleep(1)
        
        # Consolidar resultados finales
        if exitosas > 0:
            self.consolidar_resultados_finales()
        
        # Tiempo total
        tiempo_total = time.time() - inicio_total
        
        # Generar resumen
        self.generar_resumen()
        
        # Mensaje final
        print(f"\n{'='*80}")
        if exitosas == len(self.tecnicas):
            print(f"[OK] PROCESAMIENTO COMPLETO EXITOSO")
        else:
            print(f"[ADVERTENCIA] PROCESAMIENTO FINALIZADO CON ADVERTENCIAS")
        print(f"   Exitosas: {exitosas}/{len(self.tecnicas)}")
        print(f"   Tiempo total: {tiempo_total:.2f} segundos ({tiempo_total/60:.1f} minutos)")
        print(f"{'='*80}\n")
        
        return exitosas == len(self.tecnicas)


def main():
    """Función principal"""
    try:
        procesador = ProcesadorCompleto()
        exito = procesador.ejecutar()
        sys.exit(0 if exito else 1)
        
    except KeyboardInterrupt:
        print("\n\n[ADVERTENCIA] Procesamiento interrumpido por el usuario")
        print("   Saliendo...\n")
        sys.exit(1)
        
    except Exception as e:
        print(f"\n[ERROR CRITICO] {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
