"""
SCRIPT PRINCIPAL : DÉMONSTRATION COMPLÈTE
==========================================

Ce script exécute les 6 étapes de la chaîne d'extraction de factures.

Étapes:
1. Captation: Charger l'image/PDF de la facture
2. Prétraitement: Optimiser l'image pour l'OCR
3. OCR: Extraire le texte brut
4. Extraction: Extraire les données structurées
5. Validation: Valider la cohérence des données
6. Export: Exporter dans plusieurs formats

Auteur: KODJO Messanh Yaovi
Expert en: Intelligence Artificielle & Data Science
Date: 5 Février 2026
"""

import os
import sys
import time
from datetime import datetime
from PIL import Image


def afficher_banniere():
    """Affiche la bannière du programme."""
    print()
    print("=" * 80)
    print(" " * 20 + "DÉMONSTRATION DE FAISABILITÉ")
    print(" " * 15 + "InvoiceExtract - Extraction OCR+NLP")
    print("=" * 80)
    print()
    print("Chef de Projet     : KODJO Messanh Yaovi")
    print("Expert en          : Intelligence Artificielle & Data Science")
    print("Version            : 1.0")
    print("Date               : 5 Février 2026")
    print()
    print("=" * 80)
    print()


def verifier_dependances():
    """
    Vérifie que toutes les dépendances sont installées.
    
    Returns:
        bool: True si toutes les dépendances sont présentes
    """
    print(" Vérification des dépendances...")
    print()
    
    dependances = {
        'PIL': 'pillow',
        'pdf2image': 'pdf2image',
        'pytesseract': 'pytesseract'
    }
    
    manquantes = []
    
    for module, package in dependances.items():
        try:
            __import__(module)
            print(f"    {package}")
        except ImportError:
            print(f"    {package} (manquant)")
            manquantes.append(package)
    
    print()
    
    if manquantes:
        print(f" Dépendances manquantes: {', '.join(manquantes)}")
        print()
        print("Pour installer:")
        print(f"   pip install {' '.join(manquantes)}")
        print()
        return False
    
    print(" Toutes les dépendances sont installées")
    print()
    return True


def executer_etape1(fichier_entree):
    """
    Exécute l'étape 1: Captation.
    
    Args:
        fichier_entree (str): Chemin du fichier d'entrée
        
    Returns:
        str: Chemin de l'image capturée
    """
    print()
    print("┌" + "─" * 78 + "┐")
    print("│" + " " * 30 + "ÉTAPE 1 / 6" + " " * 37 + "│")
    print("│" + " " * 33 + "CAPTATION" + " " * 36 + "│")
    print("└" + "─" * 78 + "┘")
    print()
    
    from demo_etapes.etape1_captation import capturer_facture, sauvegarder_apercu
    
    try:
        print(f" Chargement du fichier: {fichier_entree}")
        print()
        
        image = capturer_facture(fichier_entree)
        
        output_path = 'output/etape1_image_capturee.jpg'
        sauvegarder_apercu(image, output_path)
        
        print()
        print(" Étape 1 complétée avec succès!")
        print(f"   Image capturée: {output_path}")
        print()
        
        return output_path
        
    except Exception as e:
        print()
        print(f" Erreur à l'étape 1: {str(e)}")
        raise


def executer_etape2(image_path):
    """
    Exécute l'étape 2: Prétraitement.
    
    Args:
        image_path (str): Chemin de l'image d'entrée
        
    Returns:
        str: Chemin de l'image prétraitée
    """
    print()
    print("┌" + "─" * 78 + "┐")
    print("│" + " " * 30 + "ÉTAPE 2 / 6" + " " * 37 + "│")
    print("│" + " " * 29 + "PRÉTRAITEMENT" + " " * 34 + "│")
    print("└" + "─" * 78 + "┘")
    print()
    
    from demo_etapes.etape2_pretraitement import pretraiter_image
    
    try:
        print(f"️  Chargement de l'image: {image_path}")
        print()
        
        image = Image.open(image_path)
        
        image_pretraitee = pretraiter_image(image)
        
        output_path = 'output/etape2_apres_pretraitement.jpg'
        image_pretraitee.save(output_path)
        
        print()
        print(" Étape 2 complétée avec succès!")
        print(f"   Image prétraitée: {output_path}")
        print()
        
        return output_path
        
    except Exception as e:
        print()
        print(f" Erreur à l'étape 2: {str(e)}")
        raise


def executer_etape3(image_path):
    """
    Exécute l'étape 3: OCR.
    
    Args:
        image_path (str): Chemin de l'image prétraitée
        
    Returns:
        str: Chemin du fichier texte extrait
    """
    print()
    print("┌" + "─" * 78 + "┐")
    print("│" + " " * 30 + "ÉTAPE 3 / 6" + " " * 37 + "│")
    print("│" + " " * 35 + "OCR" + " " * 40 + "│")
    print("└" + "─" * 78 + "┘")
    print()
    
    from demo_etapes.etape3_ocr import extraire_texte_ocr
    
    try:
        print(f" Extraction du texte depuis: {image_path}")
        print()
        
        image = Image.open(image_path)
        
        texte = extraire_texte_ocr(image)
        
        output_path = 'output/etape3_texte_extrait.txt'
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(texte)
        
        print()
        print(" Étape 3 complétée avec succès!")
        print(f"   Texte extrait: {output_path}")
        print(f"   Longueur: {len(texte)} caractères")
        print()
        
        return output_path
        
    except Exception as e:
        print()
        print(f" Erreur à l'étape 3: {str(e)}")
        raise


def executer_etape4(texte_path):
    """
    Exécute l'étape 4: Extraction.
    
    Args:
        texte_path (str): Chemin du fichier texte
        
    Returns:
        str: Chemin du fichier de données extraites
    """
    print()
    print("┌" + "─" * 78 + "┐")
    print("│" + " " * 30 + "ÉTAPE 4 / 6" + " " * 37 + "│")
    print("│" + " " * 31 + "EXTRACTION" + " " * 36 + "│")
    print("└" + "─" * 78 + "┘")
    print()
    
    from demo_etapes.etape4_extraction import (
        extraire_numero_facture,
        extraire_date,
        extraire_fournisseur,
        extraire_montant_ht,
        extraire_tva,
        extraire_montant_ttc
    )
    
    try:
        print(f" Chargement du texte: {texte_path}")
        print()
        
        with open(texte_path, 'r', encoding='utf-8') as f:
            texte = f.read()
        
        print(f" Texte chargé: {len(texte)} caractères")
        print()
        
        # Extraire tous les champs
        print(" Extraction des champs...")
        print()
        
        numero = extraire_numero_facture(texte)
        date = extraire_date(texte)
        fournisseur = extraire_fournisseur(texte)
        montant_ht = extraire_montant_ht(texte)
        tva_taux, tva_montant = extraire_tva(texte)
        montant_ttc = extraire_montant_ttc(texte)
        
        # Sauvegarder les résultats
        output_path = 'output/etape4_donnees_extraites.txt'
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(f"Numéro de facture: {numero if numero else 'N/A'}\n")
            f.write(f"Date d'émission: {date if date else 'N/A'}\n")
            f.write(f"Fournisseur: {fournisseur if fournisseur else 'N/A'}\n")
            f.write(f"Montant HT: {montant_ht if montant_ht else 'N/A'} €\n")
            f.write(f"TVA: {tva_montant if tva_montant else 'N/A'} € ({tva_taux if tva_taux else 'N/A'})\n")
            f.write(f"Montant TTC: {montant_ttc if montant_ttc else 'N/A'} €\n")
        
        print()
        print(" Étape 4 complétée avec succès!")
        print(f"   Données extraites: {output_path}")
        nb_extraits = sum(1 for x in [numero, date, fournisseur, montant_ht, tva_taux, montant_ttc] if x is not None)
        print(f"   Champs extraits: {nb_extraits}/6")
        print()
        
        return output_path
        
    except Exception as e:
        print()
        print(f" Erreur à l'étape 4: {str(e)}")
        raise


def executer_etape5(donnees_path):
    """
    Exécute l'étape 5: Validation.
    
    Args:
        donnees_path (str): Chemin du fichier de données
        
    Returns:
        str: Chemin du fichier de validation
    """
    print()
    print("┌" + "─" * 78 + "┐")
    print("│" + " " * 30 + "ÉTAPE 5 / 6" + " " * 37 + "│")
    print("│" + " " * 31 + "VALIDATION" + " " * 36 + "│")
    print("└" + "─" * 78 + "┘")
    print()
    
    from demo_etapes.etape5_validation import valider_donnees, sauvegarder_validation
    
    try:
        print(f" Chargement des données: {donnees_path}")
        print()
        
        # Charger les données
        donnees = {}
        with open(donnees_path, 'r', encoding='utf-8') as f:
            lignes = f.readlines()
            
            for ligne in lignes:
                if ':' in ligne:
                    cle, valeur = ligne.split(':', 1)
                    cle = cle.strip()
                    valeur = valeur.strip()
                    
                    if 'Numéro de facture' in cle:
                        donnees['numero_facture'] = valeur if valeur != 'N/A' else None
                    elif 'Date d\'émission' in cle or 'Date d' in cle:
                        donnees['date_emission'] = valeur if valeur != 'N/A' else None
                    elif 'Fournisseur' in cle:
                        donnees['fournisseur'] = valeur if valeur != 'N/A' else None
                    elif 'Montant HT' in cle:
                        try:
                            donnees['montant_ht'] = float(valeur.replace('€', '').strip()) if valeur != 'N/A' else None
                        except:
                            donnees['montant_ht'] = None
                    elif 'TVA' in cle and 'Montant' not in cle:
                        parts = valeur.split('(')
                        if len(parts) == 2:
                            try:
                                donnees['tva_montant'] = float(parts[0].replace('€', '').strip())
                                donnees['tva_taux'] = parts[1].replace(')', '').strip()
                            except:
                                donnees['tva_montant'] = None
                                donnees['tva_taux'] = None
                    elif 'Montant TTC' in cle:
                        try:
                            donnees['montant_ttc'] = float(valeur.replace('€', '').strip()) if valeur != 'N/A' else None
                        except:
                            donnees['montant_ttc'] = None
        
        print(f" Données chargées: {len(donnees)} champs")
        print()
        
        # Valider
        resultats = valider_donnees(donnees)
        
        # Sauvegarder
        output_path = 'output/etape5_validation.json'
        sauvegarder_validation(resultats, output_path)
        
        print()
        print(" Étape 5 complétée avec succès!")
        print(f"   Validation: {output_path}")
        print(f"   Score: {resultats['score_qualite']:.1f}%")
        print(f"   Statut: {resultats['statut']}")
        print()
        
        return output_path
        
    except Exception as e:
        print()
        print(f" Erreur à l'étape 5: {str(e)}")
        raise


def executer_etape6(validation_path):
    """
    Exécute l'étape 6: Export.
    
    Args:
        validation_path (str): Chemin du fichier de validation
        
    Returns:
        dict: Résultats de l'export
    """
    print()
    print("┌" + "─" * 78 + "┐")
    print("│" + " " * 30 + "ÉTAPE 6 / 6" + " " * 37 + "│")
    print("│" + " " * 34 + "EXPORT" + " " * 37 + "│")
    print("└" + "─" * 78 + "┘")
    print()
    
    import json
    from demo_etapes.etape6_export import exporter_tout
    
    try:
        print(f" Chargement de la validation: {validation_path}")
        print()
        
        with open(validation_path, 'r', encoding='utf-8') as f:
            validation_data = json.load(f)
        
        resultats_validation = validation_data.get('resultats', {})
        donnees = resultats_validation.get('donnees', {})
        
        print(f" Validation chargée")
        print()
        
        # Exporter
        resultats = exporter_tout(donnees, resultats_validation)
        
        print()
        print(" Étape 6 complétée avec succès!")
        nb_succes = sum(1 for f in resultats['formats'] if f['statut'] == 'SUCCESS')
        print(f"   Exports réussis: {nb_succes}/3")
        print(f"   Taille totale: {resultats['taille_totale']/1024:.2f} KB")
        print()
        
        return resultats
        
    except Exception as e:
        print()
        print(f" Erreur à l'étape 6: {str(e)}")
        raise


def afficher_resume_final(temps_total):
    """
    Affiche le résumé final de l'exécution.
    
    Args:
        temps_total (float): Temps total en secondes
    """
    print()
    print("=" * 80)
    print(" " * 25 + "DÉMONSTRATION TERMINÉE")
    print("=" * 80)
    print()
    
    print(" Toutes les étapes ont été exécutées avec succès!")
    print()
    
    print(" Récapitulatif de la chaîne:")
    print()
    print("   [1] Captation       → Image capturée et convertie")
    print("   [2] Prétraitement   → Image optimisée pour OCR")
    print("   [3] OCR             → Texte extrait avec Tesseract")
    print("   [4] Extraction      → Données structurées (6 champs)")
    print("   [5] Validation      → Qualité vérifiée et score calculé")
    print("   [6] Export          → 3 formats (JSON, CSV, TXT)")
    print()
    
    print(f"⏱️  Temps total d'exécution: {temps_total:.2f} secondes")
    print()
    
    print(" Résultats disponibles dans le dossier 'output/':")
    print()
    print("   • etape1_image_capturee.jpg")
    print("   • etape2_apres_pretraitement.jpg")
    print("   • etape3_texte_extrait.txt")
    print("   • etape4_donnees_extraites.txt")
    print("   • etape5_validation.json")
    print("   • facture_export.json")
    print("   • facture_export.csv")
    print("   • facture_export.txt")
    print()
    
    print("=" * 80)
    print(" " * 20 + "DÉMONSTRATION DE FAISABILITÉ")
    print(" " * 28 + "COMPLÉTÉE!")
    print("=" * 80)
    print()


def main():
    """Fonction principale."""
    
    afficher_banniere()
    
    # Vérifier les arguments
    if len(sys.argv) < 2:
        print(" Erreur: Aucun fichier spécifié")
        print()
        print("Usage:")
        print(f"    python {sys.argv[0]} <chemin_vers_facture>")
        print()
        print("Exemple:")
        print(f"    python {sys.argv[0]} test_data/facture_test.pdf")
        print(f"    python {sys.argv[0]} test_data/facture_test.jpg")
        print()
        print("Formats supportés: PDF, JPG, PNG, TIFF, BMP")
        print()
        return 1
    
    fichier_entree = sys.argv[1]
    
    # Vérifier que le fichier existe
    if not os.path.exists(fichier_entree):
        print(f" Erreur: Fichier non trouvé: {fichier_entree}")
        print()
        return 1
    
    print(f" Fichier d'entrée: {fichier_entree}")
    print()
    
    # Vérifier les dépendances
    if not verifier_dependances():
        return 1
    
    # Créer le dossier de sortie
    os.makedirs('output', exist_ok=True)
    
    # Horodatage de départ
    temps_debut = time.time()
    
    try:
        # Exécuter les 6 étapes
        image_path = executer_etape1(fichier_entree)
        image_pretraitee_path = executer_etape2(image_path)
        texte_path = executer_etape3(image_pretraitee_path)
        donnees_path = executer_etape4(texte_path)
        validation_path = executer_etape5(donnees_path)
        resultats_export = executer_etape6(validation_path)
        
        # Calcul du temps total
        temps_total = time.time() - temps_debut
        
        # Afficher le résumé
        afficher_resume_final(temps_total)
        
        return 0
        
    except KeyboardInterrupt:
        print()
        print()
        print("=" * 80)
        print("️  INTERRUPTION PAR L'UTILISATEUR")
        print("=" * 80)
        print()
        print("La démonstration a été interrompue.")
        print()
        return 130
        
    except Exception as e:
        print()
        print()
        print("=" * 80)
        print(" ERREUR FATALE")
        print("=" * 80)
        print()
        print(f"Une erreur s'est produite: {str(e)}")
        print()
        
        import traceback
        print("Trace complète:")
        print("-" * 80)
        traceback.print_exc()
        print("-" * 80)
        print()
        
        return 1


if __name__ == '__main__':
    sys.exit(main())
