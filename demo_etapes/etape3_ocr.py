"""ETAPE 3 : EXTRACTION OCR"""

import os
import sys
from PIL import Image
import pytesseract


def extraire_texte_ocr(image):
    # Configuration Tesseract optimisée pour factures
    # OEM 3 = mode par défaut (LSTM + Legacy)
    # PSM 4 = Assume a single column of text of variable sizes
    # PSM 6 = Assume a single uniform block of text
    config = '--oem 3 --psm 4 -l fra+eng'
    
    # Essayer d'abord avec PSM 4
    texte = pytesseract.image_to_string(image, config=config)
    
    # Si peu de texte, essayer avec PSM 6
    if len(texte.strip()) < 50:
        config = '--oem 3 --psm 6 -l fra+eng'
        texte = pytesseract.image_to_string(image, config=config)
    
    # Si toujours peu de texte, essayer avec l'image originale non binarisée
    if len(texte.strip()) < 50 and image.mode == '1':
        config = '--oem 3 --psm 3 -l fra+eng'
        texte = pytesseract.image_to_string(image.convert('L'), config=config)
    
    return texte


def sauvegarder_texte(texte, output_path='output/etape3_texte_extrait.txt'):
    output_dir = os.path.dirname(output_path)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(texte)


def main():
    if len(sys.argv) < 2:
        sys.exit(1)
    
    image_path = sys.argv[1]
    
    if not os.path.exists(image_path):
        sys.exit(1)
    
    image = Image.open(image_path)
    texte = extraire_texte_ocr(image)
    sauvegarder_texte(texte)
    return 0


if __name__ == '__main__':
    sys.exit(main())
