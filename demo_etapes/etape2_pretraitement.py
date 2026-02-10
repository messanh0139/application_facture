"""ETAPE 2 : PRETRAITEMENT DE L'IMAGE"""

import os
import sys
from PIL import Image, ImageEnhance, ImageFilter

def calculer_seuil_otsu(histogram, total_pixels):
    total = sum(i * histogram[i] for i in range(256))
    sumB, wB, maximum, threshold = 0, 0, 0.0, 128
    
    for i in range(256):
        wB += histogram[i]
        if wB == 0:
            continue
        
        wF = total_pixels - wB
        if wF == 0:
            break
        
        sumB += i * histogram[i]
        mB = sumB / wB
        mF = (total - sumB) / wF
        between = wB * wF * (mB - mF) ** 2
        
        if between > maximum:
            threshold = i
            maximum = between
    
    return threshold


def pretraiter_image(image):
    # Redimensionner si l'image est trop petite (améliore l'OCR)
    width, height = image.size
    if width < 1500:
        ratio = 1500 / width
        new_size = (int(width * ratio), int(height * ratio))
        image = image.resize(new_size, Image.Resampling.LANCZOS)
    
    # Convertir en niveaux de gris
    image_gray = image.convert('L')
    
    # Augmenter fortement le contraste
    enhancer_contrast = ImageEnhance.Contrast(image_gray)
    image_contrast = enhancer_contrast.enhance(3.0)
    
    # Augmenter la netteté
    enhancer_sharpness = ImageEnhance.Sharpness(image_contrast)
    image_sharp = enhancer_sharpness.enhance(2.5)
    
    # Augmenter la luminosité
    enhancer_brightness = ImageEnhance.Brightness(image_sharp)
    image_bright = enhancer_brightness.enhance(1.3)
    
    # Appliquer un filtre pour réduire le bruit
    image_filtered = image_bright.filter(ImageFilter.MedianFilter(size=3))
    
    # Calculer le seuil d'Otsu pour la binarisation
    histogram = image_filtered.histogram()
    total_pixels = image_filtered.size[0] * image_filtered.size[1]
    threshold = calculer_seuil_otsu(histogram, total_pixels)
    
    # Binariser l'image
    image_binary = image_filtered.point(lambda p: 0 if p < threshold else 255, mode='1')
    
    return image_binary


def sauvegarder_images(image_avant, image_apres, output_dir='output'):
    os.makedirs(output_dir, exist_ok=True)
    image_avant.save(f'{output_dir}/etape2_avant_pretraitement.jpg', quality=95)
    image_apres.save(f'{output_dir}/etape2_apres_pretraitement.jpg')


def main():
    if len(sys.argv) < 2:
        sys.exit(1)
    
    image_path = sys.argv[1]
    
    if not os.path.exists(image_path):
        sys.exit(1)
    
    image = Image.open(image_path)
    image_preprocessed = pretraiter_image(image)
    sauvegarder_images(image, image_preprocessed)
    return 0


if __name__ == '__main__':
    sys.exit(main())
