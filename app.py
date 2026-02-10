"""
InvoiceExtract - Application Web Streamlit
Extraction automatisée de données de factures avec OCR + NLP

Fonctionnalités:
- Upload de factures (PDF, images)
- Extraction OCR + NLP (13 champs)
- Validation automatique
- Export multi-formats (JSON, CSV, TXT)
"""

import streamlit as st
import sys
import os
import json
import logging
from io import BytesIO
from datetime import datetime
from pathlib import Path
from PIL import Image
import re

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Ajouter le dossier demo_etapes au chemin Python
demo_etapes_path = os.path.join(os.path.dirname(__file__), 'demo_etapes')
if demo_etapes_path not in sys.path:
    sys.path.insert(0, demo_etapes_path)

# Importer les fonctions depuis les scripts pédagogiques
from demo_etapes.etape1_captation import capturer_facture
from demo_etapes.etape2_pretraitement import pretraiter_image
from demo_etapes.etape3_ocr import extraire_texte_ocr
from demo_etapes.etape4_extraction import (
    extraire_numero_facture, extraire_date, extraire_fournisseur,
    extraire_montant_ht, extraire_tva, extraire_montant_ttc,
    extraire_adresse_fournisseur, extraire_telephone, extraire_email,
    extraire_siret, extraire_numero_tva_intracommunautaire,
    extraire_conditions_paiement, extraire_date_echeance
)
from demo_etapes.etape5_validation import valider_donnees

logger.info("Modules de démonstration chargés avec succès")


# Configuration de la page
st.set_page_config(
    page_title="InvoiceExtract - Extraction de Factures",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personnalisé amélioré
st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        color: #1E88E5;
        margin-bottom: 1rem;
        animation: fadeIn 1s;
    }
    .sub-header {
        font-size: 1.2rem;
        text-align: center;
        color: #666;
        margin-bottom: 2rem;
    }
    .success-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        margin: 1rem 0;
    }
    .info-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #d1ecf1;
        border: 1px solid #bee5eb;
        margin: 1rem 0;
    }
    .warning-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #fff3cd;
        border: 1px solid #ffeaa7;
        margin: 1rem 0;
    }
    .json-display {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid #dee2e6;
        font-family: 'Courier New', monospace;
    }
    @keyframes fadeIn {
        from { opacity: 0; }
        to { opacity: 1; }
    }
    .stProgress > div > div > div > div {
        background-color: #1E88E5;
    }
    </style>
""", unsafe_allow_html=True)


# Constantes
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
SUPPORTED_FORMATS = {
    'pdf': ['.pdf'],
    'image': ['.png', '.jpg', '.jpeg', '.tiff', '.tif', '.bmp']
}


def initialize_session_state():
    """Initialise les variables de session avec validation"""
    try:
        if 'extracted_text' not in st.session_state:
            st.session_state.extracted_text = None
        
        if 'extracted_data' not in st.session_state:
            st.session_state.extracted_data = None
        
        if 'processing_time' not in st.session_state:
            st.session_state.processing_time = None
        
        if 'file_info' not in st.session_state:
            st.session_state.file_info = None
        
        logger.info("Session initialisée")
            
    except Exception as e:
        logger.error(f"Erreur initialisation session : {e}")
        st.error(f" Erreur d'initialisation : {e}")
        st.stop()


def validate_file(uploaded_file) -> tuple[bool, str]:
    """
    Valide le fichier uploadé
    
    Returns:
        tuple: (is_valid, error_message)
    """
    if uploaded_file is None:
        return False, "Aucun fichier sélectionné"
    
    # Vérifier la taille
    if uploaded_file.size > MAX_FILE_SIZE:
        return False, f"Fichier trop volumineux ({uploaded_file.size / 1024 / 1024:.2f} MB > 10 MB)"
    
    if uploaded_file.size == 0:
        return False, "Fichier vide"
    
    # Vérifier l'extension
    file_ext = Path(uploaded_file.name).suffix.lower()
    all_supported = SUPPORTED_FORMATS['pdf'] + SUPPORTED_FORMATS['image']
    
    if file_ext not in all_supported:
        return False, f"Format non supporté : {file_ext}"
    
    logger.info(f"Fichier validé : {uploaded_file.name} ({uploaded_file.size} bytes)")
    return True, ""


def process_invoice(uploaded_file):
    """
    Traite la facture uploadée : OCR + Extraction avec indicateurs de progression
    
    Args:
        uploaded_file: Fichier uploadé via Streamlit
        
    Returns:
        tuple: (texte_extrait, données_structurées, temps_traitement)
    """
    start_time = datetime.now()
    
    # Valider le fichier
    is_valid, error_msg = validate_file(uploaded_file)
    if not is_valid:
        st.error(f" {error_msg}")
        return None, None, None
    
    # Déterminer le type de fichier
    file_ext = Path(uploaded_file.name).suffix.lower()
    file_type = 'pdf' if file_ext == '.pdf' else 'image'
    
    logger.info(f"Début traitement : {uploaded_file.name} (type: {file_type})")
    
    # Créer une barre de progression globale
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    temp_path = None
    
    try:
        # Étape 1: Captation - Sauvegarder temporairement le fichier
        status_text.text("Étape 1/5 : Captation du fichier")
        progress_bar.progress(10)
        
        temp_dir = Path("temp")
        temp_dir.mkdir(exist_ok=True)
        temp_path = temp_dir / uploaded_file.name
        
        with open(temp_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        # Capturer l'image
        image = capturer_facture(str(temp_path))
        progress_bar.progress(20)
        
        # Étape 2: Prétraitement
        status_text.text(" Étape 2/5 : Prétraitement de l'image")
        progress_bar.progress(30)
        image_pretraitee = pretraiter_image(image)
        progress_bar.progress(40)
        
        # Étape 3: OCR - Extraction du texte
        status_text.text(" Étape 3/5 : Extraction du texte (OCR)...")
        progress_bar.progress(50)
        
        extracted_text = extraire_texte_ocr(image_pretraitee)
        
        if not extracted_text or len(extracted_text.strip()) < 10:
            st.warning("️ Peu de texte extrait. La qualité du document peut être insuffisante.")
            logger.warning(f"Texte extrait court : {len(extracted_text)} caractères")
        
        progress_bar.progress(60)
        logger.info(f"OCR terminé : {len(extracted_text)} caractères extraits")
        
        # Étape 4: Extraction des informations structurées
        status_text.text(" Étape 4/5 : Extraction des informations (NLP)...")
        progress_bar.progress(70)
        
        # Extraire tous les champs
        numero = extraire_numero_facture(extracted_text)
        date = extraire_date(extracted_text)
        fournisseur = extraire_fournisseur(extracted_text)
        adresse = extraire_adresse_fournisseur(extracted_text)
        telephone = extraire_telephone(extracted_text)
        email = extraire_email(extracted_text)
        siret = extraire_siret(extracted_text)
        numero_tva_intra = extraire_numero_tva_intracommunautaire(extracted_text)
        montant_ht = extraire_montant_ht(extracted_text)
        tva_info = extraire_tva(extracted_text)
        tva_taux = tva_info['taux'] if tva_info else None
        tva_montant = tva_info['montant'] if tva_info else None
        montant_ttc = extraire_montant_ttc(extracted_text)
        conditions_paiement = extraire_conditions_paiement(extracted_text)
        date_echeance = extraire_date_echeance(extracted_text)
        
        extracted_data = {
            'numero_facture': numero,
            'date': date,
            'fournisseur': fournisseur,
            'adresse_fournisseur': adresse,
            'telephone': telephone,
            'email': email,
            'siret': siret,
            'numero_tva_intracommunautaire': numero_tva_intra,
            'montant_ht': montant_ht,
            'tva_taux': tva_taux,
            'tva_montant': tva_montant,
            'montant_ttc': montant_ttc,
            'conditions_paiement': conditions_paiement,
            'date_echeance': date_echeance,
            'montant': montant_ttc,  # Alias pour compatibilité
            'tva': tva_taux  # Alias pour compatibilité
        }
        
        progress_bar.progress(80)
        
        # Étape 5: Validation
        status_text.text(" Étape 5/5 : Validation des données")
        progress_bar.progress(85)
        
        # Validation silencieuse (sans affichage)
        donnees_validation = {
            'numero_facture': numero,
            'date': date,
            'fournisseur': fournisseur,
            'montant_ht': montant_ht,
            'tva': {'taux': tva_taux, 'montant': tva_montant} if tva_taux is not None and tva_montant is not None else None,
            'montant_ttc': montant_ttc
        }
        
        import io
        import contextlib
        
        # Capturer la sortie pour ne pas polluer l'interface
        f = io.StringIO()
        with contextlib.redirect_stdout(f):
            validations, score_qualite = valider_donnees(donnees_validation)
        
        # Ajouter les métadonnées
        extracted_data['meta'] = {
            'fichier': uploaded_file.name,
            'taille_fichier': uploaded_file.size,
            'type': file_type,
            'date_traitement': datetime.now().isoformat(),
            'longueur_texte': len(extracted_text),
            'score_qualite': score_qualite,
            'statut_validation': 'VALIDE' if score_qualite >= 70 else 'INVALIDE'
        }
        
        progress_bar.progress(95)
        
        # Nettoyer les fichiers temporaires
        try:
            temp_path.unlink()
        except:
            pass
        
        progress_bar.progress(100)
        status_text.text(" Traitement terminé !")
        
        # Calculer le temps de traitement
        processing_time = (datetime.now() - start_time).total_seconds()
        logger.info(f"Traitement terminé en {processing_time:.2f}s")
        
        # Nettoyer les indicateurs après un court délai
        import time
        time.sleep(1)
        progress_bar.empty()
        status_text.empty()
        
        return extracted_text, extracted_data, processing_time
    
    except Exception as e:
        logger.error(f"Erreur lors du traitement : {e}", exc_info=True)
        st.error(f" Erreur lors du traitement : {str(e)}")
        
        # Afficher plus de détails pour le debug
        import traceback
        with st.expander("Détails de l'erreur (pour debug)"):
            st.code(traceback.format_exc())
        
        return None, None, None
    
    finally:
        # Nettoyer les fichiers temporaires
        if temp_path and temp_path.exists():
            try:
                temp_path.unlink()
            except Exception as e:
                logger.warning(f"Impossible de supprimer le fichier temporaire : {e}")


def display_results(extracted_text, extracted_data, processing_time):
    """
    Affiche les résultats de l'extraction de manière améliorée
    
    Args:
        extracted_text (str): Texte brut extrait
        extracted_data (dict): Données structurées extraites
        processing_time (float): Temps de traitement en secondes
    """
    st.markdown("---")
    
    # En-tête des résultats avec métriques
    col1, col2, col3 = st.columns(3)
    col1.metric("Temps de traitement", f"{processing_time:.2f}s")
    col2.metric(" Caractères extraits", len(extracted_text))
    
    # Compter les champs trouvés (exclure meta et alias)
    excluded_keys = ['meta', 'montant', 'tva']  # Ce sont des alias
    fields_found = sum(1 for k, v in extracted_data.items() 
                      if k not in excluded_keys and v not in [None, 'Non trouvé', ''])
    total_fields = 13  # Nombre total de champs possibles
    col3.metric(" Champs trouvés", f"{fields_found}/{total_fields}")
    
    st.markdown("##  Résultats de l'Extraction")
    
    # Créer deux colonnes
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("###  Informations Extraites")
        
        # Afficher les informations clés
        if extracted_data:
            # Fournisseur
            fournisseur = extracted_data.get('fournisseur', 'Non trouvé')
            if fournisseur and fournisseur != 'Non trouvé':
                st.success(f" Fournisseur : {fournisseur}")
            else:
                st.error(f" Fournisseur : Non trouvé")
            
            # Adresse
            adresse = extracted_data.get('adresse_fournisseur')
            if adresse:
                st.info(f" Adresse : {adresse}")
            
            # Téléphone
            telephone = extracted_data.get('telephone')
            if telephone:
                st.info(f" Téléphone : {telephone}")
            
            # Email
            email = extracted_data.get('email')
            if email:
                st.info(f" Email : {email}")
            
            # SIRET
            siret = extracted_data.get('siret')
            if siret:
                st.info(f" SIRET : {siret}")
            
            # N° TVA Intracommunautaire
            num_tva_intra = extracted_data.get('numero_tva_intracommunautaire')
            if num_tva_intra:
                st.info(f" N° TVA Intracomm. : {num_tva_intra}")
            
            st.markdown("")
            
            # Numéro facture
            numero = extracted_data.get('numero_facture')
            if numero:
                st.success(f" N° Facture : {numero}")
            else:
                st.error(" N° Facture : Non trouvé")
            
            # Date
            date = extracted_data.get('date')
            if date:
                st.success(f" Date : {date}")
            else:
                st.error(" Date : Non trouvée")
            
            # Date échéance
            date_echeance = extracted_data.get('date_echeance')
            if date_echeance:
                st.info(f" Date échéance : {date_echeance}")
            
            # Conditions de paiement
            conditions = extracted_data.get('conditions_paiement')
            if conditions:
                st.info(f" Conditions paiement : {conditions}")
            
            st.write("")  
            
            # Montant HT
            montant_ht = extracted_data.get('montant_ht')
            if montant_ht:
                st.success(f" Montant HT : {montant_ht} €")
            else:
                st.warning(" Montant HT : Non trouvé")
            
            # TVA
            tva_taux = extracted_data.get('tva_taux')
            tva_montant = extracted_data.get('tva_montant')
            if tva_taux and tva_montant:
                st.success(f" TVA : {tva_taux}% ({tva_montant} €)")
            elif tva_taux:
                st.warning(f" TVA : {tva_taux}%")
            else:
                st.warning(" TVA : Non trouvée")
            
            # Montant TTC
            montant_ttc = extracted_data.get('montant_ttc')
            if montant_ttc:
                st.success(f" Montant TTC : {montant_ttc} €")
            else:
                st.error(" Montant TTC : Non trouvé")
            
            st.write("")  
            
            # JSON complet avec métadonnées
            st.markdown("####  Données Complètes (JSON)")
            json_str = json.dumps(extracted_data, indent=2, ensure_ascii=False)
            st.code(json_str, language='json')
            
            # Boutons d'export
            col_btn1, col_btn2 = st.columns(2)
            with col_btn1:
                st.download_button(
                    label=" Télécharger JSON",
                    data=json_str,
                    file_name=f"invoice_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json",
                    use_container_width=True
                )
            
            with col_btn2:
                # Export CSV (données principales)
                csv_data = "Champ,Valeur\n"
                csv_data += f"Fournisseur,{fournisseur if fournisseur else 'N/A'}\n"
                csv_data += f"Adresse,{adresse if adresse else 'N/A'}\n"
                csv_data += f"Telephone,{telephone if telephone else 'N/A'}\n"
                csv_data += f"Email,{email if email else 'N/A'}\n"
                csv_data += f"SIRET,{siret if siret else 'N/A'}\n"
                csv_data += f"Numero TVA Intra,{num_tva_intra if num_tva_intra else 'N/A'}\n"
                csv_data += f"Numero Facture,{numero if numero else 'N/A'}\n"
                csv_data += f"Date,{date if date else 'N/A'}\n"
                csv_data += f"Date Echeance,{date_echeance if date_echeance else 'N/A'}\n"
                csv_data += f"Conditions Paiement,{conditions if conditions else 'N/A'}\n"
                csv_data += f"Montant HT,{montant_ht if montant_ht else 'N/A'}\n"
                csv_data += f"TVA Taux,{tva_taux if tva_taux else 'N/A'}\n"
                csv_data += f"TVA Montant,{tva_montant if tva_montant else 'N/A'}\n"
                csv_data += f"Montant TTC,{montant_ttc if montant_ttc else 'N/A'}\n"
                
                st.download_button(
                    label=" Télécharger CSV",
                    data=csv_data,
                    file_name=f"invoice_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv",
                    use_container_width=True
                )
        else:
            st.warning(" Aucune information n'a pu être extraite.")
    
    with col2:
        st.markdown("###  Texte Brut Extrait (OCR)")
        
        if extracted_text:
            # Statistiques du texte
            word_count = len(extracted_text.split())
            char_count = len(extracted_text)
            line_count = len(extracted_text.split('\n'))
            
            stat_col1, stat_col2, stat_col3 = st.columns(3)
            stat_col1.metric("Mots", word_count)
            stat_col2.metric("Caractères", char_count)
            stat_col3.metric("Lignes", line_count)
            
            # Texte complet dans un expander
            with st.expander(" Voir le texte complet", expanded=False):
                st.text_area(
                    "Texte extrait par Tesseract OCR",
                    extracted_text,
                    height=500,
                    disabled=True
                )
            
            # Bouton pour copier le texte
            st.download_button(
                label=" Télécharger le texte",
                data=extracted_text,
                file_name=f"ocr_text_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                mime="text/plain",
                use_container_width=True
            )
        else:
            st.error(" Aucun texte n'a pu être extrait.")


def main():
    """Fonction principale de l'application avec gestion d'erreurs robuste"""
    
    try:
        # Initialiser la session
        initialize_session_state()
        
        # En-tête
        st.markdown('<div class="main-header"> InvoiceExtract</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="sub-header">Extraction Automatisée de Données de Factures (OCR + NLP)</div>',
            unsafe_allow_html=True
        )
        st.markdown(
            '<p style="text-align: center; color: #666; font-size: 14px; margin-top: -10px;">Projet réalisé par: <strong>KODJO Messanh Yaovi</strong></p>',
            unsafe_allow_html=True
        )
        
        # Sidebar - Informations
        with st.sidebar:
            st.markdown("##  À Propos")
            st.markdown("""
            **InvoiceExtract** utilise l'Intelligence Artificielle pour extraire 
            automatiquement les informations clés de vos factures.
            
            ###  Informations Extraites
            -  Fournisseur
            -  Montant
            -  Date de facture
            -  Numéro de facture
            -  TVA
            """)
            
            st.markdown("---")
            st.markdown("###  Formats Supportés")
            st.markdown("""
            **Documents :**
            - PDF (.pdf)
            
            **Images :**
            - PNG (.png)
            - JPEG (.jpg, .jpeg)
            - TIFF (.tiff, .tif)
            - BMP (.bmp)
            
            **Limite :** 10 MB par fichier
            """)
        
        # Zone principale pour le téléversement et le traitement
        st.markdown("##  Téléverser une facture")
        
        uploaded_file = st.file_uploader(
            "Choisissez un fichier (PDF ou Image)",
            type=['pdf', 'png', 'jpg', 'jpeg', 'tiff', 'tif', 'bmp'],
            help="Formats supportés : PDF, PNG, JPG, JPEG, TIFF, BMP (max 10 MB)"
        )
        
        if uploaded_file is not None:
            # Valider le fichier
            is_valid, error_msg = validate_file(uploaded_file)
            
            if not is_valid:
                st.error(f" {error_msg}")
            else:
                # Afficher les informations du fichier
                col1, col2, col3 = st.columns(3)
                col1.metric(" Nom", uploaded_file.name)
                col2.metric(" Taille", f"{uploaded_file.size / 1024:.2f} KB")
                col3.metric(" Type", uploaded_file.type)
                
                # Afficher l'aperçu du fichier (si image)
                if uploaded_file.type.startswith('image'):
                    with st.expander(" Aperçu de l'image", expanded=True):
                        st.image(uploaded_file, caption="Facture uploadée", use_container_width=True)
                
                # Bouton de traitement
                if st.button(" Analyser la Facture", type="primary", use_container_width=True):
                    # Traiter la facture
                    extracted_text, extracted_data, processing_time = process_invoice(uploaded_file)
                    
                    if extracted_text and extracted_data:
                        st.session_state.extracted_text = extracted_text
                        st.session_state.extracted_data = extracted_data
                        st.session_state.processing_time = processing_time
                        st.success(" Extraction terminée avec succès !")
                    else:
                        st.error(" L'extraction a échoué. Vérifiez la qualité du document.")
        
        # Afficher les résultats si disponibles
        if st.session_state.extracted_text and st.session_state.extracted_data:
            display_results(
                st.session_state.extracted_text,
                st.session_state.extracted_data,
                st.session_state.processing_time or 0
            )
        
        # Footer
        st.markdown("---")
        st.markdown("""
        <div style='text-align: center; color: #666; padding: 2rem 0;'>
            <p> Pour toute question : kmessanhyaovi@gmail.com</p>
        </div>
        """, unsafe_allow_html=True)
    
    except Exception as e:
        logger.error(f"Erreur fatale : {e}", exc_info=True)
        st.error(f" Erreur fatale : {e}")
        st.error("Veuillez recharger la page ou contacter le support.")


if __name__ == "__main__":
    main()
