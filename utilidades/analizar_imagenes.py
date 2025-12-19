import kagglehub
import os
import random
import shutil
from pathlib import Path
from PIL import Image
import matplotlib.pyplot as plt

# Download latest version
path = kagglehub.dataset_download("soumikrakshit/dark-face-dataset")

print("Path to dataset files:", path)

# Buscar todas las imágenes en el dataset
image_extensions = ['.jpg', '.jpeg', '.png', '.bmp']
all_images = []

for root, dirs, files in os.walk(path):
    for file in files:
        if any(file.lower().endswith(ext) for ext in image_extensions):
            all_images.append(os.path.join(root, file))

print(f"\nTotal de imágenes encontradas: {len(all_images)}")

# Seleccionar 4 imágenes aleatorias
if len(all_images) >= 4:
    selected_images = random.sample(all_images, 4)
else:
    print("No hay suficientes imágenes en el dataset")
    exit()

# Crear carpeta para guardar las imágenes seleccionadas
output_dir = Path("imagenes_seleccionadas")
output_dir.mkdir(exist_ok=True)

# Procesar y guardar las imágenes con información
fig, axes = plt.subplots(2, 2, figsize=(12, 12))
axes = axes.ravel()

for idx, img_path in enumerate(selected_images):
    # Cargar la imagen
    img = Image.open(img_path)
    
    # Obtener información de la imagen
    width, height = img.size
    mode = img.mode
    format_img = img.format
    file_size = os.path.getsize(img_path) / 1024  # KB
    
    # Información del archivo
    filename = os.path.basename(img_path)
    relative_path = os.path.relpath(img_path, path)
    
    print(f"\n--- Imagen {idx + 1} ---")
    print(f"Nombre: {filename}")
    print(f"Ruta relativa: {relative_path}")
    print(f"Dimensiones: {width}x{height}")
    print(f"Modo: {mode}")
    print(f"Formato: {format_img}")
    print(f"Tamaño: {file_size:.2f} KB")
    
    # Guardar copia de la imagen
    output_path = output_dir / f"imagen_{idx + 1}_{filename}"
    shutil.copy2(img_path, output_path)
    print(f"Guardada en: {output_path}")
    
    # Mostrar la imagen en el subplot
    axes[idx].imshow(img)
    axes[idx].set_title(f"{filename}\n{width}x{height} - {file_size:.1f}KB", fontsize=10)
    axes[idx].axis('off')

plt.tight_layout()
plt.savefig(output_dir / "visualizacion_4_imagenes.png", dpi=150, bbox_inches='tight')
print(f"\nVisualización guardada en: {output_dir / 'visualizacion_4_imagenes.png'}")
plt.show()

print(f"\n✓ Proceso completado. {len(selected_images)} imágenes guardadas en '{output_dir}'")
