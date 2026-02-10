"""ETAPE 1 : CAPTATION DE L'IMAGE"""

import os
import sys
from pdf2image import convert_from_path
from PIL import Image


def capturer_facture(file_path):
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Fichier non trouve: {file_path}")
    
    extension = os.path.splitext(file_path)[1].lower()
    
    if extension == '.pdf':
        images = convert_from_path(
            file_path, 
            dpi=300,
            fmt='jpeg',
            thread_count=2
        )
        image = images[0]
        
    elif extension in ['.jpg', '.jpeg', '.png', '.tiff', '.tif', '.bmp', '.gif', '.webp']:
        image = Image.open(file_path)
    else:
        raise ValueError(f"Format non supporte: {extension}")
    
    if image.mode not in ['RGB', 'L']:
        image = image.convert('RGB')
    
    return image


def sauvegarder_apercu(image, output_path='output/etape1_image_capturee.jpg'):
    output_dir = os.path.dirname(output_path)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
    image.save(output_path, quality=95)


def main():
    if len(sys.argv) < 2:
        sys.exit(1)
    
    fichier_entree = sys.argv[1]
    
    image = capturer_facture(fichier_entree)
    sauvegarder_apercu(image)
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
