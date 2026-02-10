"""
Générateur de Facture de Test
==============================

Crée une image de facture de test pour la démonstration.

Auteur: KODJO Messanh Yaovi
Date: 5 Février 2026
"""

from PIL import Image, ImageDraw, ImageFont
import os


def creer_facture_test(output_path='test_data/facture_test.jpg'):
    """
    Crée une facture de test au format image.
    
    Args:
        output_path (str): Chemin de sortie
    """
    print(" Création d'une facture de test...")
    print()
    
    # Créer une image A4 à 300 DPI (2480 x 3508 pixels)
    largeur = 2480
    hauteur = 3508
    
    # Fond blanc
    image = Image.new('RGB', (largeur, hauteur), 'white')
    draw = ImageDraw.Draw(image)
    
    # Utiliser la police par défaut de PIL
    try:
        # Essayer de charger une police système
        font_titre = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 80)
        font_normal = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 50)
        font_petit = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 40)
    except:
        # Utiliser la police par défaut si pas disponible
        font_titre = ImageFont.load_default()
        font_normal = ImageFont.load_default()
        font_petit = ImageFont.load_default()
    
    # Marges
    marge_gauche = 200
    y = 200
    
    # En-tête - Logo et nom entreprise
    draw.rectangle([marge_gauche, y, marge_gauche + 600, y + 150], 
                   fill='#2E86AB', outline='#2E86AB')
    draw.text((marge_gauche + 30, y + 40), "ACME CORP", fill='white', font=font_titre)
    
    y += 200
    
    # Coordonnées entreprise
    draw.text((marge_gauche, y), "123 Rue du Commerce", fill='black', font=font_petit)
    y += 60
    draw.text((marge_gauche, y), "75001 Paris, France", fill='black', font=font_petit)
    y += 60
    draw.text((marge_gauche, y), "Tel: +33 1 23 45 67 89", fill='black', font=font_petit)
    y += 60
    draw.text((marge_gauche, y), "Email: contact@acmecorp.fr", fill='black', font=font_petit)
    
    y += 150
    
    # Titre FACTURE
    draw.text((marge_gauche, y), "FACTURE", fill='#2E86AB', font=font_titre)
    
    y += 150
    
    # Numéro et date
    draw.text((marge_gauche, y), "Numéro de facture: FAC-2026-001234", fill='black', font=font_normal)
    y += 80
    draw.text((marge_gauche, y), "Date d'émission: 15/01/2026", fill='black', font=font_normal)
    
    y += 150
    
    # Client
    draw.text((marge_gauche, y), "Facturé à:", fill='#2E86AB', font=font_normal)
    y += 80
    draw.text((marge_gauche, y), "Société: TECH SOLUTIONS SARL", fill='black', font=font_petit)
    y += 60
    draw.text((marge_gauche, y), "45 Avenue des Champs-Élysées", fill='black', font=font_petit)
    y += 60
    draw.text((marge_gauche, y), "75008 Paris", fill='black', font=font_petit)
    
    y += 150
    
    # Ligne de séparation
    draw.line([(marge_gauche, y), (largeur - marge_gauche, y)], fill='#2E86AB', width=3)
    
    y += 80
    
    # Tableau des articles - En-tête
    draw.rectangle([marge_gauche, y, largeur - marge_gauche, y + 80], 
                   fill='#E8F4F8', outline='#2E86AB', width=2)
    
    col1 = marge_gauche + 30
    col2 = marge_gauche + 1000
    col3 = marge_gauche + 1400
    col4 = marge_gauche + 1800
    
    draw.text((col1, y + 20), "Description", fill='black', font=font_normal)
    draw.text((col2, y + 20), "Quantité", fill='black', font=font_normal)
    draw.text((col3, y + 20), "Prix Unit.", fill='black', font=font_normal)
    draw.text((col4, y + 20), "Total", fill='black', font=font_normal)
    
    y += 80
    
    # Ligne 1
    draw.rectangle([marge_gauche, y, largeur - marge_gauche, y + 80], 
                   outline='#CCCCCC', width=1)
    draw.text((col1, y + 20), "Service de consulting", fill='black', font=font_petit)
    draw.text((col2, y + 20), "10", fill='black', font=font_petit)
    draw.text((col3, y + 20), "500.00 €", fill='black', font=font_petit)
    draw.text((col4, y + 20), "5,000.00 €", fill='black', font=font_petit)
    
    y += 80
    
    # Ligne 2
    draw.rectangle([marge_gauche, y, largeur - marge_gauche, y + 80], 
                   outline='#CCCCCC', width=1)
    draw.text((col1, y + 20), "Formation équipe", fill='black', font=font_petit)
    draw.text((col2, y + 20), "5", fill='black', font=font_petit)
    draw.text((col3, y + 20), "800.00 €", fill='black', font=font_petit)
    draw.text((col4, y + 20), "4,000.00 €", fill='black', font=font_petit)
    
    y += 80
    
    # Ligne 3
    draw.rectangle([marge_gauche, y, largeur - marge_gauche, y + 80], 
                   outline='#CCCCCC', width=1)
    draw.text((col1, y + 20), "Support technique", fill='black', font=font_petit)
    draw.text((col2, y + 20), "12", fill='black', font=font_petit)
    draw.text((col3, y + 20), "250.00 €", fill='black', font=font_petit)
    draw.text((col4, y + 20), "3,000.00 €", fill='black', font=font_petit)
    
    y += 150
    
    # Totaux
    y_totaux = y
    
    # Sous-total HT
    draw.text((col3, y), "Montant HT:", fill='black', font=font_normal)
    draw.text((col4, y), "12,000.00 €", fill='black', font=font_normal)
    
    y += 80
    
    # TVA
    draw.text((col3, y), "TVA (20%):", fill='black', font=font_normal)
    draw.text((col4, y), "2,400.00 €", fill='black', font=font_normal)
    
    y += 80
    
    # Ligne de séparation
    draw.line([(col3, y), (largeur - marge_gauche, y)], fill='#2E86AB', width=3)
    
    y += 30
    
    # Total TTC
    draw.rectangle([col3 - 20, y - 10, largeur - marge_gauche + 20, y + 80], 
                   fill='#2E86AB')
    draw.text((col3, y + 10), "TOTAL TTC:", fill='white', font=font_titre)
    draw.text((col4, y + 10), "14,400.00 €", fill='white', font=font_titre)
    
    y += 150
    
    # Conditions de paiement
    y = hauteur - 600
    draw.text((marge_gauche, y), "Conditions de paiement:", fill='#2E86AB', font=font_normal)
    y += 80
    draw.text((marge_gauche, y), "Paiement à 30 jours", fill='black', font=font_petit)
    y += 60
    draw.text((marge_gauche, y), "Virement bancaire - IBAN: FR76 1234 5678 9012 3456 7890 123", fill='black', font=font_petit)
    
    y += 120
    
    # Mention légale
    draw.text((marge_gauche, y), "ACME CORP - SARL au capital de 50,000 € - SIRET: 123 456 789 00012", 
              fill='#666666', font=font_petit)
    y += 60
    draw.text((marge_gauche, y), "TVA Intracommunautaire: FR12 123456789", 
              fill='#666666', font=font_petit)
    
    # Créer le dossier de sortie si nécessaire
    output_dir = os.path.dirname(output_path)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
    
    # Sauvegarder l'image
    image.save(output_path, 'JPEG', quality=95, dpi=(300, 300))
    
    taille = os.path.getsize(output_path)
    
    print(f" Facture de test créée:")
    print(f"   • Fichier: {output_path}")
    print(f"   • Dimensions: {largeur}x{hauteur} pixels")
    print(f"   • Résolution: 300 DPI")
    print(f"   • Taille: {taille/1024:.1f} KB")
    print()
    print(" Contenu de la facture:")
    print("   • Numéro: FAC-2026-001234")
    print("   • Date: 15/01/2026")
    print("   • Fournisseur: ACME CORP")
    print("   • Montant HT: 12,000.00 €")
    print("   • TVA (20%): 2,400.00 €")
    print("   • Montant TTC: 14,400.00 €")
    print()
    print(" Vous pouvez maintenant tester la démonstration:")
    print(f"   python run_demo_etapes.py {output_path}")
    print()


if __name__ == '__main__':
    creer_facture_test()
