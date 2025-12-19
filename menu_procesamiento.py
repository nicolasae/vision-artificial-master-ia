"""
Menu Interactivo de Procesamiento de Imágenes
Sistema de menú para ejecutar todas las técnicas de procesamiento disponibles
"""

import os
import sys
import subprocess
from pathlib import Path

class MenuProcesamiento:
    """Clase para gestionar el menú interactivo de procesamiento de imágenes"""
    
    def __init__(self):
        self.directorio_base = Path(__file__).parent
        self.python_exe = sys.executable
        
        # Scripts disponibles
        self.scripts = {
            '1': {
                'nombre': 'Corrección Gamma',
                'script': 'scripts/correccion_gamma.py',
                'descripcion': 'Ajuste de brillo mediante transformación potencial (γ)',
                'uso': 'Imágenes oscuras (γ<1) o claras (γ>1)',
                'graficas': '4 paneles: curva gamma, imagen original/procesada, histogramas'
            },
            '2': {
                'nombre': 'Transformación Logarítmica',
                'script': 'scripts/transformacion_log.py',
                'descripcion': 'Compresión de rango dinámico mediante log',
                'uso': 'Imágenes HDR, espectros, detalles en sombras',
                'graficas': '6 paneles: curva log, imágenes, histogramas, métricas'
            },
            '3': {
                'nombre': 'Ecualización de Histograma',
                'script': 'scripts/ecualizacion_histograma.py',
                'descripcion': 'Redistribución de intensidades mediante CDF',
                'uso': 'Bajo contraste, mejora global',
                'graficas': '6 paneles: CDF, imágenes, histogramas comparativos'
            },
            '4': {
                'nombre': 'Estiramiento Lineal',
                'script': 'scripts/estiramiento_lineal.py',
                'descripcion': 'Normalización al rango completo [0,1]',
                'uso': 'Rango dinámico reducido, normalización',
                'graficas': '6 paneles: función lineal, 3 imágenes (original/atenuada/estirada), histogramas'
            },
            '5': {
                'nombre': 'Estiramiento No Lineal (Sigmoide)',
                'script': 'scripts/estiramiento_no_lineal.py',
                'descripcion': 'Estiramiento selectivo mediante función sigmoide',
                'uso': 'Contraste selectivo en rangos específicos',
                'graficas': '6 paneles: curva sigmoide, imágenes, histogramas, tabla de métricas'
            },
            '6': {
                'nombre': 'Transformación Negativa',
                'script': 'scripts/transformacion_negativa.py',
                'descripcion': 'Inversión de intensidades (I_neg = 255 - I)',
                'uso': 'Mamografías, rayos X, astronomía',
                'graficas': '6 paneles: función inversión, imágenes, histogramas, diferencias'
            },
            '7': {
                'nombre': 'Procesamiento Completo',
                'script': 'scripts/ejecutar_procesamiento_completo.py',
                'descripcion': 'Ejecuta todas las técnicas secuencialmente',
                'uso': 'Comparación exhaustiva de todas las técnicas',
                'graficas': 'Genera todas las visualizaciones de cada técnica'
            },
            'C': {
                'nombre': 'Comparación Visual de Resultados',
                'script': 'utilidades/visualizador_resultados.py',
                'descripcion': 'Genera comparación lado a lado de todas las técnicas',
                'uso': 'Ver todas las técnicas juntas con ranking de métricas',
                'graficas': 'Panel comparativo con todas las técnicas + ranking por SSIM/SNR'
            }
        }
    
    def limpiar_pantalla(self):
        """Limpia la pantalla según el sistema operativo"""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def mostrar_banner(self):
        """Muestra el banner del sistema"""
        print("=" * 80)
        print(" " * 15 + "SISTEMA DE PROCESAMIENTO DE IMÁGENES")
        print(" " * 20 + "Visión Artificial - Master IA")
        print("=" * 80)
        print()
    
    def mostrar_menu_principal(self):
        """Muestra el menú principal con todas las opciones"""
        self.limpiar_pantalla()
        self.mostrar_banner()
        
        print("📋 TÉCNICAS DE PROCESAMIENTO DISPONIBLES:\n")
        
        for key, info in self.scripts.items():
            print(f"  [{key}] {info['nombre']}")
            print(f"      • {info['descripcion']}")
            print(f"      • Uso: {info['uso']}")
            print(f"      📊 Gráficas: {info['graficas']}")
            print()
        
        print("=" * 80)
        print("\n🛠️  HERRAMIENTAS ADICIONALES:\n")
        print("  [8] 📊 Ver estadísticas de imágenes")
        print("  [9] 📁 Abrir carpeta de resultados")
        print("  [V] 🖼️  Ver ejemplo de gráficas generadas")
        print("  [C] 🎨 Comparador visual de resultados (ejecutar después de procesar)")
        print("\n  [0] ❌ Salir")
        print("\n" + "=" * 80)
    
    def mostrar_info_imagenes(self):
        """Muestra información sobre las imágenes disponibles"""
        carpeta = self.directorio_base / "imagenes_seleccionadas"
        
        if not carpeta.exists():
            print("\n⚠️  La carpeta 'imagenes_seleccionadas' no existe")
            print(f"   Crear en: {carpeta}")
            return
        
        imagenes = list(carpeta.glob("*.png"))
        
        if not imagenes:
            print("\n⚠️  No hay imágenes PNG en 'imagenes_seleccionadas'")
            print("   Agregar archivos .png para procesar")
            return
        
        print(f"\n✓ {len(imagenes)} imagen(es) encontrada(s):\n")
        for i, img in enumerate(imagenes, 1):
            size_mb = img.stat().st_size / (1024 * 1024)
            print(f"  {i}. {img.name} ({size_mb:.2f} MB)")
    
    def ejecutar_script(self, script_name):
        """Ejecuta un script de procesamiento"""
        script_path = self.directorio_base / script_name
        
        if not script_path.exists():
            print(f"\n❌ Error: El script '{script_name}' no existe")
            input("\nPresiona Enter para continuar...")
            return
        
        print(f"\n{'='*80}")
        print(f"🚀 Ejecutando: {script_name}")
        print(f"{'='*80}\n")
        
        try:
            # Ejecutar el script y mostrar salida en tiempo real
            proceso = subprocess.Popen(
                [self.python_exe, str(script_path)],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                universal_newlines=True
            )
            
            # Mostrar salida línea por línea
            for linea in proceso.stdout:
                print(linea, end='')
            
            proceso.wait()
            
            if proceso.returncode == 0:
                print(f"\n\n✅ Procesamiento completado exitosamente")
            else:
                print(f"\n\n⚠️  El proceso terminó con código: {proceso.returncode}")
                
        except Exception as e:
            print(f"\n❌ Error al ejecutar el script: {e}")
        
        input("\n\nPresiona Enter para volver al menú...")
    
    def abrir_carpeta_resultados(self):
        """Abre el explorador de archivos en la carpeta de resultados"""
        print("\n📁 Abriendo explorador de archivos...")
        
        carpetas = [
            "correcciones_gamma",
            "transformaciones_logaritmicas",
            "ecualizacion_histograma",
            "estiramiento_lineal",
            "estiramiento_no_lineal",
            "transformaciones_negativas",
            "procesamiento_completo"
        ]
        
        print("\nCarpetas de resultados disponibles:")
        for i, carpeta in enumerate(carpetas, 1):
            path = self.directorio_base / carpeta
            existe = "✓" if path.exists() else "✗"
            print(f"  [{i}] {existe} {carpeta}")
        
        print(f"\n  [0] Abrir directorio base")
        print(f"  [X] Volver al menú")
        
        opcion = input("\nSelecciona carpeta a abrir: ").strip()
        
        if opcion.upper() == 'X':
            return
        
        try:
            if opcion == '0':
                path = self.directorio_base
            else:
                idx = int(opcion) - 1
                if 0 <= idx < len(carpetas):
                    path = self.directorio_base / carpetas[idx]
                    if not path.exists():
                        print(f"\n⚠️  La carpeta '{carpetas[idx]}' no existe aún")
                        input("\nPresiona Enter para continuar...")
                        return
                else:
                    print("\n❌ Opción inválida")
                    input("\nPresiona Enter para continuar...")
                    return
            
            # Abrir explorador según SO
            if os.name == 'nt':  # Windows
                os.startfile(path)
            elif sys.platform == 'darwin':  # macOS
                subprocess.run(['open', path])
            else:  # Linux
                subprocess.run(['xdg-open', path])
            
            print(f"\n✓ Carpeta abierta: {path.name}")
            
        except Exception as e:
            print(f"\n❌ Error al abrir carpeta: {e}")
        
        input("\nPresiona Enter para continuar...")
    
    def mostrar_estadisticas(self):
        """Muestra estadísticas del sistema"""
        self.limpiar_pantalla()
        self.mostrar_banner()
        
        print("📊 ESTADÍSTICAS DEL SISTEMA\n")
        
        # Información de imágenes
        self.mostrar_info_imagenes()
        
        # Información de scripts
        print(f"\n✓ {len(self.scripts)} técnicas de procesamiento disponibles")
        
        # Verificar carpetas de resultados
        carpetas_existentes = []
        carpetas = [
            "correcciones_gamma",
            "transformaciones_logaritmicas", 
            "ecualizacion_histograma",
            "estiramiento_lineal",
            "estiramiento_no_lineal",
            "transformaciones_negativas"
        ]
        
        for carpeta in carpetas:
            path = self.directorio_base / carpeta
            if path.exists():
                # Contar subcarpetas (resultados)
                resultados = [d for d in path.iterdir() if d.is_dir()]
                if resultados:
                    carpetas_existentes.append(f"{carpeta}: {len(resultados)} resultado(s)")
        
        if carpetas_existentes:
            print("\n📁 Resultados procesados:\n")
            for info in carpetas_existentes:
                print(f"  • {info}")
        else:
            print("\n⚠️  No se han generado resultados aún")
        
        # Información del entorno
        print(f"\n💻 Entorno de ejecución:")
        print(f"  • Python: {sys.version.split()[0]}")
        print(f"  • Ejecutable: {self.python_exe}")
        print(f"  • Directorio: {self.directorio_base}")
        
    def mostrar_ejemplos_graficas(self):
        """Muestra información sobre las gráficas que se generan"""
        self.limpiar_pantalla()
        self.mostrar_banner()
        
        print("🖼️  GRÁFICAS GENERADAS POR CADA TÉCNICA\n")
        print("=" * 80)
        
        print("\n📊 Todas las técnicas generan visualizaciones completas con 4-6 paneles:\n")
        
        ejemplos = [
            ("Panel 1", "Función matemática de transformación (curva característica)"),
            ("Panel 2", "Imagen original en escala de grises"),
            ("Panel 3", "Imagen procesada con la técnica aplicada"),
            ("Panel 4", "Histogramas comparativos (original vs procesada)"),
            ("Panel 5", "Diferencia absoluta entre imágenes (opcional)"),
            ("Panel 6", "Tabla de métricas de calidad (SSIM, SNR, entropía, etc.)")
        ]
        
        for panel, desc in ejemplos:
            print(f"  • {panel}: {desc}")
        
        print("\n" + "=" * 80)
        print("\n📁 ARCHIVOS GENERADOS POR IMAGEN:\n")
        
        archivos = [
            ("imagen_procesada_*.png", "Resultado visual del procesamiento"),
            ("metricas_*.txt", "Archivo de texto con todas las métricas calculadas"),
            ("visualizacion_*.png", "Gráfica comparativa completa (4-6 paneles)")
        ]
        
        for archivo, desc in archivos:
            print(f"  • {archivo:<30} → {desc}")
        
        print("\n" + "=" * 80)
        print("\n🎨 EJEMPLO DE ESTRUCTURA DE VISUALIZACIÓN:\n")
        
        print("""
    ┌─────────────────┬─────────────────┬─────────────────┐
    │  Curva de       │  Imagen         │  Imagen         │
    │  Transformación │  Original       │  Procesada      │
    │  (matemática)   │  (entrada)      │  (resultado)    │
    ├─────────────────┼─────────────────┼─────────────────┤
    │  Histogramas    │  Diferencia     │  Métricas       │
    │  Comparativos   │  Absoluta       │  de Calidad     │
    │  (overlayed)    │  (cambios)      │  (SSIM, SNR)    │
    └─────────────────┴─────────────────┴─────────────────┘
        """)
        
        print("=" * 80)
        print("\n📈 MÉTRICAS INCLUIDAS EN LAS GRÁFICAS:\n")
        
        metricas = [
            ("SSIM", "Similaridad estructural (0-1, mayor es más similar)"),
            ("SNR", "Relación señal-ruido en dB (>10 dB es buena calidad)"),
            ("PSNR", "Peak Signal-to-Noise Ratio (>30 dB excelente)"),
            ("Entropía", "Complejidad de la imagen (bits de información)"),
            ("Desv. Estándar", "Medida de contraste (mayor = más contraste)"),
            ("Rango Dinámico", "Valores mínimo y máximo de intensidad")
        ]
        
        for metrica, desc in metricas:
            print(f"  • {metrica:<18} → {desc}")
        
        print("\n" + "=" * 80)
        print("\n💡 TIPS:\n")
        print("  • Las gráficas se guardan en alta resolución (150 DPI)")
        print("  • Formato PNG con compresión sin pérdida")
        print("  • Incluyen colorbars para interpretación de intensidades")
        print("  • Los histogramas están normalizados para comparación directa")
        print("  • Las curvas matemáticas muestran la transformación exacta aplicada")
        
        input("\n\nPresiona Enter para volver al menú...")
    
    def ejecutar(self):
        """Loop principal del menú"""
        while True:
            self.mostrar_menu_principal()
            self.mostrar_info_imagenes()
            
            opcion = input("\n👉 Selecciona una opción: ").strip().upper()
            
            if opcion == '0':
                self.limpiar_pantalla()
                print("\n👋 Gracias por usar el sistema de procesamiento de imágenes")
                print("   ¡Hasta pronto!\n")
                break
            
            elif opcion == '8':
                self.mostrar_estadisticas()
            
            elif opcion == 'V':
                self.mostrar_ejemplos_graficas()
            
            elif opcion == 'C':
                # Ejecutar comparador de resultados
                if 'C' in self.scripts:
                    self.ejecutar_script(self.scripts['C']['script'])
                else:
                    print("\n⚠️  Comparador no disponible")
                    input("\nPresiona Enter para continuar...")
            
            elif opcion in self.scripts:
                info = self.scripts[opcion]
                self.ejecutar_script(info['script'])
            elif opcion in self.scripts:
                info = self.scripts[opcion]
                self.ejecutar_script(info['script'])
            
            else:
                print("\n❌ Opción inválida. Intenta de nuevo.")
                input("\nPresiona Enter para continuar...")
                print("\n❌ Opción inválida. Intenta de nuevo.")
                input("\nPresiona Enter para continuar...")


def main():
    """Función principal"""
    try:
        menu = MenuProcesamiento()
        menu.ejecutar()
    except KeyboardInterrupt:
        print("\n\n⚠️  Programa interrumpido por el usuario")
        print("   Saliendo...\n")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error inesperado: {e}")
        input("\nPresiona Enter para salir...")
        sys.exit(1)


if __name__ == "__main__":
    main()
