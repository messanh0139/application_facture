# Démonstration Étape par Étape - InvoiceExtract

##  Vue d'ensemble

Ce dossier contient les scripts de démonstration pédagogique du système InvoiceExtract. Chaque script représente une étape de la chaîne d'extraction et peut être exécuté indépendamment pour mieux comprendre le processus.

**Auteur**: KODJO Messanh Yaovi  
**Expert en**: Intelligence Artificielle & Data Science  
**Date**: 5 Février 2026


##  Les 6 Étapes

### Étape 1 : Captation 
**Fichier**: `etape1_captation.py`

Charge une facture (PDF ou image) et la convertit en image exploitable.

**Fonctionnalités**:
- Support PDF (conversion automatique en image à 300 DPI)
- Support formats images (JPG, PNG, TIFF, BMP)
- Validation des propriétés (dimensions, résolution)
- Conversion RGB si nécessaire
- Avertissements qualité

**Utilisation**:
```bash
python demo_etapes/etape1_captation.py test_data/facture_test.pdf
```

**Sortie**: `output/etape1_image_capturee.jpg`

### Étape 2 : Prétraitement ️
**Fichier**: `etape2_pretraitement.py`

Optimise l'image pour améliorer la qualité de l'OCR.

**Transformations appliquées**:
1. Conversion en niveaux de gris
2. Amélioration du contraste (×1.5)
3. Amélioration de la netteté (×2.0)
4. Réduction du bruit (filtre médian 3×3)
5. Binarisation (méthode d'Otsu)

**Utilisation**:
```bash
python demo_etapes/etape2_pretraitement.py output/etape1_image_capturee.jpg
```

**Sortie**: 
- `output/etape2_avant_pretraitement.jpg`
- `output/etape2_apres_pretraitement.jpg`

### Étape 3 : OCR 
**Fichier**: `etape3_ocr.py`

Extrait le texte brut de l'image prétraitée avec Tesseract OCR.

**Fonctionnalités**:
- Configuration Tesseract optimale (OEM 3, PSM 6)
- Support multilingue (français/anglais)
- Analyse de qualité du texte extrait
- Métriques de performance

**Utilisation**:
```bash
python demo_etapes/etape3_ocr.py output/etape2_apres_pretraitement.jpg
```

**Sortie**: `output/etape3_texte_extrait.txt`

### Étape 4 : Extraction 
**Fichier**: `etape4_extraction.py`

Extrait les données structurées du texte brut avec NLP et regex.

**Champs extraits**:
- Numéro de facture
- Date d'émission
- Nom du fournisseur
- Montant HT (Hors Taxes)
- TVA (taux et montant)
- Montant TTC (Toutes Taxes Comprises)

**Utilisation**:
```bash
python demo_etapes/etape4_extraction.py output/etape3_texte_extrait.txt
```

**Sortie**: `output/etape4_donnees_extraites.txt`

### Étape 5 : Validation 
**Fichier**: `etape5_validation.py`

Valide la cohérence et la qualité des données extraites.

**Validations effectuées**:
- Format du numéro de facture
- Cohérence de la date (pas future, pas trop ancienne)
- Présence du fournisseur
- Cohérence mathématique (HT + TVA = TTC ± 0.01€)
- Montants positifs
- Taux de TVA standard français (20%, 10%, 5.5%, 2.1%)

**Scoring**:
- ≥ 85% : VALIDE 
- 60-84% : ATTENTION ️
- < 60% : INVALIDE 

**Utilisation**:
```bash
python demo_etapes/etape5_validation.py output/etape4_donnees_extraites.txt
```

**Sortie**: `output/etape5_validation.json`

### Étape 6 : Export 
**Fichier**: `etape6_export.py`

Exporte les résultats dans plusieurs formats.

**Formats d'export**:
- **JSON**: Format structuré pour intégration système
- **CSV**: Format tabulaire pour Excel/Google Sheets
- **TXT**: Rapport lisible humain

**Utilisation**:
```bash
python demo_etapes/etape6_export.py output/etape5_validation.json
```

**Sorties**: 
- `output/facture_export.json`
- `output/facture_export.csv`
- `output/facture_export.txt`


##  Exécution Automatique Complète

Pour exécuter toutes les étapes d'un seul coup, utilisez le script principal :

```bash
python run_demo_etapes.py test_data/facture_test.pdf
```

Ce script:
-  Vérifie les dépendances
-  Exécute les 6 étapes séquentiellement
-  Affiche la progression détaillée
-  Génère un rapport de synthèse
-  Calcule le temps d'exécution total



##  Prérequis

### Dépendances Python

```bash
pip install pillow pdf2image pytesseract
```

### Tesseract OCR

**Ubuntu/Debian**:
```bash
sudo apt-get install tesseract-ocr tesseract-ocr-fra
```

**macOS**:
```bash
brew install tesseract tesseract-lang
```

**Windows**:
Télécharger l'installateur depuis: https://github.com/UB-Mannheim/tesseract/wiki



##  Structure des Fichiers

```
InvoiceExtract/
├── demo_etapes/
│   ├── etape1_captation.py         # Étape 1
│   ├── etape2_pretraitement.py     # Étape 2
│   ├── etape3_ocr.py               # Étape 3
│   ├── etape4_extraction.py        # Étape 4
│   ├── etape5_validation.py        # Étape 5
│   └── etape6_export.py            # Étape 6
├── run_demo_etapes.py              # Script principal
├── README_DEMO_ETAPES.md           # Ce fichier
├── test_data/                      # Données de test
└── output/                         # Résultats (créé auto)
```

##  Exemple d'Exécution Complète

```bash
# 1. Captation
$ python demo_etapes/etape1_captation.py test_data/facture_test.pdf
 Image capturée: output/etape1_image_capturee.jpg

# 2. Prétraitement
$ python demo_etapes/etape2_pretraitement.py output/etape1_image_capturee.jpg
 Image prétraitée: output/etape2_apres_pretraitement.jpg

# 3. OCR
$ python demo_etapes/etape3_ocr.py output/etape2_apres_pretraitement.jpg
 Texte extrait: output/etape3_texte_extrait.txt (2450 caractères)

# 4. Extraction
$ python demo_etapes/etape4_extraction.py output/etape3_texte_extrait.txt
 Données extraites: 6/6 champs

# 5. Validation
$ python demo_etapes/etape5_validation.py output/etape4_donnees_extraites.txt
 Score de qualité: 95.0% (VALIDE)

# 6. Export
$ python demo_etapes/etape6_export.py output/etape5_validation.json
 Exports réussis: 3/3 (JSON, CSV, TXT)
```

---

##  Approche Pédagogique

Chaque script est conçu pour:

1. **Expliquer** ce qu'il fait avec des commentaires détaillés
2. **Montrer** les résultats intermédiaires à chaque étape
3. **Calculer** des statistiques et métriques de qualité
4. **Afficher** des messages informatifs avec emojis pour la clarté
5. **Sauvegarder** les résultats pour inspection manuelle

### Avantages de l'approche étape par étape

 **Compréhension**: Chaque étape est isolée et compréhensible  
 **Débogage**: Facile d'identifier où un problème survient  
 **Flexibilité**: Possibilité de modifier une étape sans tout casser  
 **Enseignement**: Idéal pour expliquer à des non-techniques  
 **Test**: Chaque étape peut être testée indépendamment  

---

##  Personnalisation

### Modifier les paramètres OCR

Dans `etape3_ocr.py`, ligne 40:
```python
config = '--oem 3 --psm 6 -l fra+eng'
```

Options PSM utiles:
- `3`: Segmentation automatique complète
- `6`: Bloc de texte uniforme (recommandé pour factures)
- `4`: Colonne de texte unique

### Ajuster les seuils de validation

Dans `etape5_validation.py`:
```python
# Tolérance d'arrondi (ligne 170)
if difference < 0.01:  # Modifier cette valeur

# Âge maximum de facture (ligne 85)
if age_jours > 730:  # 2 ans, ajustable
```

### Ajouter de nouveaux champs d'extraction

Dans `etape4_extraction.py`, créer une nouvelle fonction:
```python
def extraire_nouveau_champ(texte):
    """Extraire un nouveau champ."""
    pattern = r'VOTRE_REGEX'
    match = re.search(pattern, texte)
    return match.group(1) if match else None
```

---

##  Métriques de Performance

Temps d'exécution typique (facture A4, 300 DPI):
- Étape 1 (Captation): ~0.2s
- Étape 2 (Prétraitement): ~0.5s
- Étape 3 (OCR): ~2-5s ⏱️ (le plus long)
- Étape 4 (Extraction): ~0.1s
- Étape 5 (Validation): ~0.05s
- Étape 6 (Export): ~0.1s

**Total**: ~3-6 secondes pour une facture complète

---

##  Dépannage

### Problème: "Tesseract not found"
**Solution**: Installer Tesseract et vérifier le PATH
```bash
# Tester l'installation
tesseract --version
```

### Problème: "No text extracted"
**Causes possibles**:
- Image de mauvaise qualité (< 150 DPI)
- Document scanné de travers
- Contraste insuffisant

**Solutions**:
- Utiliser une image de meilleure résolution
- Ajuster les paramètres de prétraitement

### Problème: "Aucun champ extrait"
**Solutions**:
- Vérifier que le texte OCR contient bien les informations
- Adapter les regex dans `etape4_extraction.py`
- Vérifier la langue OCR (français activé?)

---

##  Support

Pour toute question ou problème:
- **Chef de Projet**: KODJO Messanh Yaovi
- **Documentation**: Voir `GESTION_PROJET.md` et `DEMO_FAISABILITE.md`
- **Code source**: Chaque fichier contient des commentaires détaillés

---

##  Prochaines Étapes

Après avoir compris la démonstration:

1.  Tester avec vos propres factures
2.  Adapter les regex à vos formats spécifiques
3.  Intégrer dans votre système via l'API JSON
4.  Entraîner un modèle ML pour améliorer l'extraction
5.  Déployer en production avec Streamlit (`app.py`)

---

##  Licence

© 2026 KODJO Messanh Yaovi - InvoiceExtract  
Tous droits réservés.

---

**Bonne découverte du système InvoiceExtract! **
