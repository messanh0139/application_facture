"""ETAPE 4 : EXTRACTION DE DONNEES - VERSION UNIVERSELLE"""

import os
import sys
import re


def extraire_numero_facture(texte):
    """Extraction universelle du numéro de document (facture, BL, devis, etc.)"""
    patterns = [
        # Bons de livraison (priorité haute)
        r'(?:BL|B\.L\.)\s*[:\-№#]?\s*(\d{6,})',
        r'(?:Bon|BON)\s+(?:de\s+)?(?:livraison|LIVRAISON)\s*[:\-№#]?\s*([A-Z]{2,4}[:\-]?\d{4,})',
        # Factures
        r'(?:Facture|FACTURE|Invoice|INVOICE|Bill|Fatura)\s+(?:N[°o]?|№|#|n°|N°|number|num|no)?\s*[:\-]?\s*([A-Z0-9\-/]{3,15})',
        r'(?:N[°o]?|№|#)\s*(?:de\s+)?(?:facture|FACTURE|invoice|INVOICE)?\s*[:\-]?\s*([A-Z0-9\-/]{3,15})',
        # Devis
        r'(?:Devis|DEVIS|Quote|QUOTE|Quotation|Estimate)\s*(?:N°|№|n°|#|number)?\s*[:\-]?\s*([A-Z0-9\-/]{3,15})',
        # Références génériques
        r'(?:Reference|Référence|Referencia|REF|Ref)\s*[:\-]?\s*([A-Z0-9\-/]{3,15})',
        r'(?:Numero|Numéro|Número|N°|№|No|#)\s*[:\-]?\s*([A-Z0-9\-/]{3,15})',
        # Document number (anglais)
        r'(?:Document|Doc)\s+(?:number|no|#)\s*[:\-]?\s*([A-Z0-9\-/]{3,15})',
        # Pattern de secours : code alphanumérique en début (sans label)
        r'^\s*([A-Z]{2,4}[-/№]\d{4,})'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, texte, re.IGNORECASE | re.MULTILINE)
        if match:
            numero = match.group(1).strip()
            # Reconstruction pour BL si nécessaire
            if re.search(r'BL|B\.L\.', pattern, re.IGNORECASE) and not re.match(r'BL[-:]?', numero, re.IGNORECASE):
                numero = 'BL-' + numero
            # Validation : longueur minimale 3 caractères
            if len(numero) >= 3:
                return numero
    return None


def extraire_date(texte):
    """Extraction universelle de la date (multilingue, multi-formats)"""
    patterns = [
        # Français
        r'(?:Date|DATE)\s*(?:de\s+(?:facture|émission|livraison|facturation))?\s*[:\-]?\s*(\d{1,2}[/\-\.]\d{1,2}[/\-\.]\d{2,4})',
        r'(?:En\s+date\s+du|Le|le)\s*[:\-]?\s*(\d{1,2}[/\-\.]\d{1,2}[/\-\.]\d{2,4})',
        r'(?:Émis|Emis|Fait)\s+(?:le|à)\s*[:\-]?\s*(\d{1,2}[/\-\.]\d{1,2}[/\-\.]\d{2,4})',
        # Anglais
        r'(?:Date|DATE|Dated|Date of issue)\s*[:\-]?\s*(\d{1,2}[/\-\.]\d{1,2}[/\-\.]\d{2,4})',
        r'(?:Issued|Issue date)\s*[:\-]?\s*(\d{1,2}[/\-\.]\d{1,2}[/\-\.]\d{2,4})',
        # Espagnol
        r'(?:Fecha|FECHA)\s*(?:de\s+)?(?:emisión|emision)?\s*[:\-]?\s*(\d{1,2}[/\-\.]\d{1,2}[/\-\.]\d{2,4})',
        # Format sans label (date seule) - priorité plus basse
        r'\b(\d{1,2}[/\-\.]\d{1,2}[/\-\.]\d{4})\b',
        # Formats textuels (JJ mois AAAA)
        r'(\d{1,2}\s+(?:janvier|février|fevrier|mars|avril|mai|juin|juillet|août|aout|septembre|octobre|novembre|décembre|decembre)\s+\d{4})',
        r'(\d{1,2}\s+(?:january|february|march|april|may|june|july|august|september|october|november|december)\s+\d{4})',
        r'(\d{1,2}\s+(?:enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre)\s+\d{4})',
        # Format ISO (AAAA-MM-JJ)
        r'(\d{4}[/\-\.]\d{1,2}[/\-\.]\d{1,2})'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, texte, re.IGNORECASE)
        if match:
            date_str = match.group(1).strip()
            # Validation : au moins 6 caractères (JJ/MM/AA minimum)
            if len(date_str) >= 6:
                # Normaliser les séparateurs vers /
                date_str = date_str.replace('-', '/').replace('.', '/')
                return date_str
    return None


def extraire_fournisseur(texte):
    """Extraction universelle du nom du fournisseur/émetteur"""
    lignes = texte.split('\n')
    
    # Stratégie 1 : Formes juridiques (très fiable pour France/Europe)
    formes_juridiques = [
        # France
        r'([A-ZÀ-Ÿ][A-ZÀ-Ÿ\s\-\'\.]{8,70})\s+(?:-\s+)?(?:SAS|SARL|SA|EURL|SNC|SASU|SCS|GIE|EARL|SEL|SELARL|S\.A\.S|S\.A\.R\.L|S\.A\.)',
        # Ajout de mots-clés d'entreprise
        r'([A-ZÀ-Ÿ][A-ZÀ-Ÿ\s\-\'\.]{8,70})\s+(?:DISTRIBUTION|SERVICES|COMMERCE|TRADING|GROUP|GROUPE|INTERNATIONAL)',
        # Anglais
        r'([A-Z][A-Za-z\s\-\'\.]{8,70})\s+(?:Limited|Ltd|LLC|Inc|Corp|Corporation|PLC|LLP)',
        # Allemand
        r'([A-ZÄÖÜß][A-Za-zäöüß\s\-\'\.]{8,70})\s+(?:GmbH|AG|KG)',
        # Espagnol/Italien
        r'([A-ZÁÉÍÓÚÑàèìòù][A-Za-záéíóúñàèìòù\s\-\'\.]{8,70})\s+(?:S\.L\.|S\.A\.|SpA|S\.R\.L\.)'
    ]
    
    for pattern in formes_juridiques:
        match = re.search(pattern, texte, re.MULTILINE)
        if match:
            nom = match.group(0).strip()
            # Exclure les faux positifs (mots-clés de document)
            if not re.search(r'(?:Bon\s+de|Client|Destinataire|Customer|Adresse|Livraison|Delivery)', nom, re.IGNORECASE):
                return nom
    
    # Stratégie 2 : Recherche contextuelle autour de "Facture", "Bon de livraison", etc.
    for i, ligne in enumerate(lignes):
        if re.search(r'(?:facture|livraison|invoice|bill|quote|devis)', ligne, re.IGNORECASE):
            # Chercher AVANT cette ligne (nom généralement au-dessus)
            for j in range(max(0, i - 4), i):
                candidat = lignes[j].strip()
                # Nettoyer les caractères parasites OCR
                candidat_clean = re.sub(r'[^\w\sÀ-ÿ\-\.]', '', candidat)
                if 10 < len(candidat_clean) < 80:
                    # Vérifier présence de mots en majuscules ou mixtes
                    mots = candidat_clean.split()
                    mots_valides = [m for m in mots if len(m) > 2 and (m.isupper() or m.istitle())]
                    if len(mots_valides) >= 2:
                        # Exclure les lignes avec mots-clés de document
                        if not re.search(r'(?:Bon\s+de|Client|Destinataire|Document|Page)', candidat_clean, re.IGNORECASE):
                            return candidat_clean
    
    # Stratégie 3 : Première ligne du document (souvent le logo/nom)
    if lignes:
        premiere_ligne = lignes[0].strip()
        # Nettoyer
        premiere_ligne = re.sub(r'[^\w\sÀ-ÿ\-\.]', '', premiere_ligne)
        if 10 < len(premiere_ligne) < 80:
            mots = premiere_ligne.split()
            # Au moins 2 mots dont 1 en majuscules
            if len(mots) >= 2 and any(m.isupper() and len(m) > 2 for m in mots):
                # Pas un titre de document
                if not re.search(r'(?:Facture|Invoice|Bon|Quote|Devis)', premiere_ligne, re.IGNORECASE):
                    return premiere_ligne
    
    # Stratégie 4 : Labels explicites
    patterns_avec_label = [
        r'(?:Fournisseur|Vendeur|Émetteur|Emetteur|Supplier|Vendor|From|De)\s*[:\-]?\s*([A-ZÀ-Ÿ][A-Za-zÀ-ÿ\s\-\'\.]{5,70})',
        r'(?:Seller|Provider|Company name)\s*[:\-]?\s*([A-Z][A-Za-z\s\-\'\.]{5,70})'
    ]
    
    for pattern in patterns_avec_label:
        match = re.search(pattern, texte, re.IGNORECASE | re.MULTILINE)
        if match:
            nom = match.group(1).strip()
            if len(nom) > 5:
                return nom
    
    return None


def extraire_montant_ht(texte):
    """Extraction universelle du montant HT (tous formats)"""
    lignes = texte.split('\n')
    
    # Stratégie 1 : Format tableau (HT et TVA sur la même ligne ou ligne suivante)
    for i, ligne in enumerate(lignes):
        # Pattern flexible pour OCR (Total, Totat, Tota, etc.)
        if re.search(r'Tot[ao]?[alt]?\s+(?:HT|H\.T\.|hors\s+tax)', ligne, re.IGNORECASE):
            # Chercher dans les 5 lignes suivantes
            for j in range(i, min(i+6, len(lignes))):
                # Chercher ligne avec montants (gérer virgule, point, et crochets)
                montants = re.findall(r'[\[\|]?\s*([\d\s]{1,10}[,\.]\d{2})\s*(?:€|EUR|£|$|USD|GBP)?', lignes[j])
                # Si plusieurs montants sur la ligne, c'est probablement HT | TVA | TTC
                if len(montants) >= 2:
                    # Premier montant = HT
                    montant_str = montants[0].replace(' ', '').replace(',', '.')
                    try:
                        montant = float(montant_str)
                        if montant > 0:
                            return round(montant, 2)
                    except:
                        continue
                # Si un seul montant et on est sur la ligne du label
                elif len(montants) == 1 and j == i:
                    montant_str = montants[0].replace(' ', '').replace(',', '.')
                    try:
                        montant = float(montant_str)
                        if montant > 0:
                            return round(montant, 2)
                    except:
                        continue
    
    # Stratégie 2 : Patterns directs (label + montant sur même ligne)
    patterns = [
        # Français
        r'(?:Total|TOTAL|Montant|Sous[-\s]?total)\s+(?:HT|H\.T\.|hors\s+tax[e]?)\s*[:\|]?\s*([\d\s,\.]+)\s*(?:€|EUR|euros?)?',
        r'(?:HT|H\.T\.)\s*[:\|]?\s*([\d\s,\.]+)\s*(?:€|EUR)?',
        r'(?:Montant|Base)\s+(?:hors\s+)?(?:taxe|taxes|imposable)\s*[:\-]?\s*([\d\s,\.]+)\s*(?:€|EUR)?',
        # Anglais
        r'(?:Subtotal|Sub-total|Amount\s+before\s+tax|Net\s+amount)\s*[:\-]?\s*([\d\s,\.]+)\s*(?:€|EUR|£|GBP|\$|USD)?',
        r'(?:Excluding|Excl\.)\s+(?:tax|VAT|GST)\s*[:\-]?\s*([\d\s,\.]+)',
        # Espagnol
        r'(?:Base\s+imponible|Subtotal)\s*[:\-]?\s*([\d\s,\.]+)\s*(?:€|EUR)?'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, texte, re.IGNORECASE)
        if match:
            montant_str = match.group(1).replace(' ', '').replace(',', '.')
            # Gérer les milliers avec points (1.234.56 => 1234.56)
            parts = montant_str.split('.')
            if len(parts) > 2:
                montant_str = ''.join(parts[:-1]) + '.' + parts[-1]
            try:
                montant = float(montant_str)
                if montant > 0:
                    return round(montant, 2)
            except:
                continue
    
    return None


def extraire_tva(texte):
    """Extraction universelle de la TVA (taux et montant)"""
    lignes = texte.split('\n')
    
    # Stratégie 1 : Format tableau (ligne "Total TVA" puis montants en-dessous)
    for i, ligne in enumerate(lignes):
        # Pattern flexible pour OCR (Totat, Total, Tota, TVA, VAT, etc.)
        if re.search(r'Tot[ao]?[alt]?\s+(?:TVA|T\.V\.A\.|VAT|Tax|IVA)', ligne, re.IGNORECASE):
            # Chercher dans les 5 lignes suivantes
            for j in range(i, min(i+6, len(lignes))):
                montants = re.findall(r'([\d\s]{1,10}[,\.]\d{2})\s*(?:€|EUR|£|$|USD|GBP)?', lignes[j])
                # Si 2+ montants : HT | TVA | TTC
                if len(montants) >= 2:
                    # Deuxième montant = TVA
                    montant_str = montants[1].replace(' ', '').replace(',', '.')
                    try:
                        montant = float(montant_str)
                        if montant > 0:
                            # Taux par défaut (peut être affiné)
                            return {'taux': 20.0, 'montant': round(montant, 2)}
                    except:
                        continue
                # Un seul montant sur la ligne du label
                elif len(montants) == 1 and j == i:
                    montant_str = montants[0].replace(' ', '').replace(',', '.')
                    try:
                        montant = float(montant_str)
                        if montant > 0:
                            return {'taux': 20.0, 'montant': round(montant, 2)}
                    except:
                        continue
    
    # Stratégie 2 : Patterns directs avec ou sans taux
    patterns = [
        # Avec taux et montant
        r'(?:TVA|VAT|Tax|IVA|GST)\s*\(?([\d,\.]+)\s*%\)?\s*[:\|]?\s*([\d\s,\.]+)\s*(?:€|EUR|£|\$)?',
        r'(?:T\.V\.A\.|Value\s+Added\s+Tax)\s*\(?([\d,\.]+)\s*%\)?\s*[:\-]?\s*([\d\s,\.]+)',
        # Montant seulement
        r'(?:Total|TOTAL)\s+(?:TVA|VAT|Tax|IVA)\s*[:\|]?\s*([\d\s,\.]+)\s*(?:€|EUR|£|\$|USD|GBP)?',
        r'(?:Tax|VAT|TVA)\s+(?:amount|montant)\s*[:\-]?\s*([\d\s,\.]+)',
        # Format détaillé
        r'(?:Taxe|Tax)\s+(?:sur\s+)?(?:valeur|value)\s+(?:ajoutée|added)\s*\(?([\d,\.]+)\s*%?\)?\s*[:\-]?\s*([\d\s,\.]+)'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, texte, re.IGNORECASE)
        if match:
            try:
                # Deux groupes : taux + montant
                if match.lastindex == 2:
                    taux = float(match.group(1).replace(',', '.').replace(' ', ''))
                    montant_str = match.group(2).replace(' ', '').replace(',', '.')
                # Un seul groupe : montant seulement
                else:
                    taux = 20.0  # Taux standard européen par défaut
                    montant_str = match.group(1).replace(' ', '').replace(',', '.')
                
                # Gérer les milliers
                parts = montant_str.split('.')
                if len(parts) > 2:
                    montant_str = ''.join(parts[:-1]) + '.' + parts[-1]
                montant = float(montant_str)
                
                if montant > 0:
                    return {'taux': taux, 'montant': round(montant, 2)}
            except:
                continue
    
    return None


def extraire_montant_ttc(texte):
    """Extraction universelle du montant TTC (tous formats)"""
    lignes = texte.split('\n')
    
    # Stratégie 1 : "à payer" ou "Total TTC" puis montant sur ligne suivante
    for i, ligne in enumerate(lignes):
        if re.search(r'(?:à|a)\s+payer|(?:Total|TOTAL)\s+(?:TTC|T\.T\.C\.|incl|including)', ligne, re.IGNORECASE):
            # Chercher dans les 4 lignes suivantes
            for j in range(i, min(i+5, len(lignes))):
                montants = re.findall(r'([\d\s]{1,10}[,\.]\d{2})\s*(?:€|EUR|£|$|USD|GBP)?', lignes[j])
                if montants:
                    # Prendre le premier (ou dernier si plusieurs)
                    montant_str = montants[-1].replace(' ', '').replace(',', '.')
                    try:
                        montant = float(montant_str)
                        if montant > 0:
                            return round(montant, 2)
                    except:
                        continue
    
    # Stratégie 2 : Patterns directs
    patterns = [
        # Français
        r'(?:TOTAL|Total|Montant|NET)\s+(?:TTC|T\.T\.C\.|toutes\s+taxes)\s*[:\|]?\s*([\d\s,\.]+)\s*(?:€|EUR)?',
        r'(?:Total|TOTAL)\s+(?:à\s+)?(?:payer|PAYER)\s*[:\|]?\s*([\d\s,\.]+)\s*(?:€|EUR)?',
        r'(?:Net|NET)\s+(?:à\s+)?(?:payer|PAYER)\s*[:\-]?\s*([\d\s,\.]+)',
        r'TTC\s*[:\|]?\s*([\d\s,\.]+)\s*(?:€|EUR)?',
        # Anglais
        r'(?:Total|Grand\s+total|Amount\s+due|Balance\s+due)\s*[:\-]?\s*([\d\s,\.]+)\s*(?:€|EUR|£|GBP|\$|USD)?',
        r'(?:Including|Incl\.)\s+(?:tax|VAT|GST)\s*[:\-]?\s*([\d\s,\.]+)',
        r'(?:Total\s+)?(?:with|incl\.?)\s+(?:tax|VAT)\s*[:\-]?\s*([\d\s,\.]+)',
        # Espagnol
        r'(?:Total|TOTAL)\s+(?:con\s+)?(?:IVA|impuestos)\s*[:\-]?\s*([\d\s,\.]+)\s*(?:€|EUR)?',
        r'(?:Importe\s+total|Total\s+a\s+pagar)\s*[:\-]?\s*([\d\s,\.]+)'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, texte, re.IGNORECASE | re.DOTALL)
        if match:
            montant_str = match.group(1).replace(' ', '').replace(',', '.')
            parts = montant_str.split('.')
            if len(parts) > 2:
                montant_str = ''.join(parts[:-1]) + '.' + parts[-1]
            try:
                montant = float(montant_str)
                if montant > 0:
                    return round(montant, 2)
            except:
                continue
    
    return None


def extraire_adresse_fournisseur(texte):
    """Extraction de l'adresse (multilingue)"""
    patterns = [
        # Avec label
        r'(?:Adresse|Address|Dirección|Indirizzo)\s*[:\-]?\s*([^\n]{15,120})',
        # Format postal français
        r'(\d{1,5}\s+[A-Za-zÀ-ÿ\s,\-\'\.]{5,80}\s+\d{5}\s+[A-ZÀ-Ÿ\s\-]{2,40})',
        # Format avec code postal uniquement
        r'([^\n]{10,80}\s+\d{5}\s+[A-ZÀ-Ÿ][A-Za-zÀ-ÿ\s\-]{2,30})',
        # Format international
        r'([^\n]{10,80},\s*[A-Z]{2}\s+[\dA-Z\-]{3,10})'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, texte, re.IGNORECASE | re.MULTILINE)
        if match:
            adresse = match.group(1).strip()
            # Nettoyer
            adresse = re.sub(r'\s+', ' ', adresse)
            if len(adresse) > 10:
                return adresse
    return None


def extraire_telephone(texte):
    """Extraction du numéro de téléphone (formats internationaux)"""
    patterns = [
        # Avec label
        r'(?:Tel|Tél|Telephone|Phone|Telefono)\s*\.?\s*[:\-]?\s*([\d\s\.\-\+\(\)]{10,25})',
        # Format international
        r'(\+\d{1,3}[\s\.\-]?\(?\d{1,4}\)?[\s\.\-]?\d{2,4}[\s\.\-]?\d{2,4}[\s\.\-]?\d{2,4})',
        # Format national français
        r'(0[1-9][\s\.\-]?\d{2}[\s\.\-]?\d{2}[\s\.\-]?\d{2}[\s\.\-]?\d{2})',
        # Format US
        r'(\(\d{3}\)\s*\d{3}[\-\s]?\d{4})'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, texte, re.IGNORECASE)
        if match:
            tel = match.group(1).strip()
            # Validation : au moins 8 chiffres
            chiffres = re.sub(r'\D', '', tel)
            if len(chiffres) >= 8:
                return tel
    return None


def extraire_email(texte):
    """Extraction d'email (format universel)"""
    pattern = r'\b[A-Za-z0-9][A-Za-z0-9._%+-]*@[A-Za-z0-9][A-Za-z0-9.-]*\.[A-Z|a-z]{2,}\b'
    match = re.search(pattern, texte)
    if match:
        email = match.group(0)
        # Validation basique
        if '@' in email and '.' in email.split('@')[1]:
            return email.lower()
    return None


def extraire_siret(texte):
    """Extraction SIRET (France uniquement)"""
    patterns = [
        r'SIRET\s*[:\-]?\s*(\d{3}\s*\d{3}\s*\d{3}\s*\d{5})',
        r'SIRET\s*[:\-]?\s*(\d{14})',
        r'(\d{3}\s+\d{3}\s+\d{3}\s+\d{5})\b'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, texte, re.IGNORECASE)
        if match:
            siret = match.group(1).replace(' ', '')
            if len(siret) == 14 and siret.isdigit():
                return siret
    return None


def extraire_numero_tva_intracommunautaire(texte):
    """Extraction TVA intracommunautaire (Union Européenne)"""
    patterns = [
        # Français
        r'(?:TVA|VAT|N°\s+TVA)\s+(?:intra|intracommunautaire|intracommunity)\s*[:\-]?\s*([A-Z]{2}\s*[\dA-Z\s]{8,15})',
        # Format FR
        r'(FR\s*[A-Z0-9]{2}\s*\d{9})',
        # Formats européens génériques
        r'(?:VAT|TVA)\s+(?:number|no|n°|#)\s*[:\-]?\s*([A-Z]{2}[\dA-Z\s]{8,15})',
        # Pattern générique (code pays + numéro)
        r'\b([A-Z]{2}\s*[\dA-Z]{8,12})\b'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, texte, re.IGNORECASE)
        if match:
            tva = match.group(1).replace(' ', '').upper()
            # Validation : commence par 2 lettres majuscules
            if len(tva) >= 8 and tva[:2].isalpha() and tva[:2].isupper():
                return tva
    return None


def extraire_conditions_paiement(texte):
    """Extraction des conditions de paiement"""
    patterns = [
        # Français
        r'(?:Conditions?\s+de\s+)?(?:paiement|règlement)\s*[:\-]?\s*([^\n]{10,150})',
        r'(?:Paiement|Règlement)\s+(?:à\s+)?(\d+\s+jours?(?:\s+(?:fin|nets?|net|à\s+réception))?)',
        r'(?:Échéance|Echeance)\s*[:\-]?\s*([^\n]{10,80})',
        # Anglais
        r'(?:Payment\s+)?(?:terms?|conditions?)\s*[:\-]?\s*([^\n]{10,150})',
        r'(?:Payment|Due)\s+(?:in\s+)?(\d+\s+days?(?:\s+(?:net|from\s+invoice))?)',
        r'(?:Net|Due)\s+(\d+)',
        # Espagnol
        r'(?:Condiciones|Forma)\s+de\s+pago\s*[:\-]?\s*([^\n]{10,150})',
        r'(?:Plazo|Vencimiento)\s*[:\-]?\s*(\d+\s+días?)'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, texte, re.IGNORECASE)
        if match:
            conditions = match.group(1).strip()
            if len(conditions) > 3:
                return conditions
    return None


def extraire_date_echeance(texte):
    """Extraction de la date d'échéance"""
    patterns = [
        # Français
        r'(?:Date\s+)?(?:d\'|de\s+)?(?:échéance|echeance)\s*[:\-]?\s*(\d{1,2}[/\-\.]\d{1,2}[/\-\.]\d{2,4})',
        r'(?:À|A)\s+payer\s+avant\s+le\s*[:\-]?\s*(\d{1,2}[/\-\.]\d{1,2}[/\-\.]\d{2,4})',
        r'(?:Échéance|Echeance)\s+(?:de\s+paiement)?\s*[:\-]?\s*(\d{1,2}[/\-\.]\d{1,2}[/\-\.]\d{2,4})',
        # Anglais
        r'(?:Due\s+date|Payment\s+due)\s*[:\-]?\s*(\d{1,2}[/\-\.]\d{1,2}[/\-\.]\d{2,4})',
        r'(?:Pay\s+by|Due\s+by)\s*[:\-]?\s*(\d{1,2}[/\-\.]\d{1,2}[/\-\.]\d{2,4})',
        # Espagnol
        r'(?:Fecha\s+de\s+)?(?:vencimiento|pago)\s*[:\-]?\s*(\d{1,2}[/\-\.]\d{1,2}[/\-\.]\d{2,4})'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, texte, re.IGNORECASE)
        if match:
            date = match.group(1).strip()
            # Normaliser
            date = date.replace('-', '/').replace('.', '/')
            return date
    return None


def main():
    """Point d'entrée principal"""
    if len(sys.argv) < 2:
        print("Usage: python etape4_extraction.py <fichier_texte>")
        sys.exit(1)
    
    texte_path = sys.argv[1]
    
    if not os.path.exists(texte_path):
        print(f"Erreur : fichier non trouvé : {texte_path}")
        sys.exit(1)
    
    # Lire le texte OCR
    with open(texte_path, 'r', encoding='utf-8') as f:
        texte = f.read()
    
    # Extraction de toutes les données
    donnees = {
        'numero_facture': extraire_numero_facture(texte),
        'date': extraire_date(texte),
        'fournisseur': extraire_fournisseur(texte),
        'adresse_fournisseur': extraire_adresse_fournisseur(texte),
        'telephone': extraire_telephone(texte),
        'email': extraire_email(texte),
        'siret': extraire_siret(texte),
        'numero_tva_intracommunautaire': extraire_numero_tva_intracommunautaire(texte),
        'montant_ht': extraire_montant_ht(texte),
        'tva': extraire_tva(texte),
        'montant_ttc': extraire_montant_ttc(texte),
        'conditions_paiement': extraire_conditions_paiement(texte),
        'date_echeance': extraire_date_echeance(texte)
    }
    
    # Sauvegarder les résultats
    output_path = 'output/etape4_donnees_extraites.txt'
    os.makedirs('output', exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("=== DONNÉES EXTRAITES ===\n\n")
        for key, value in donnees.items():
            f.write(f"{key}: {value}\n")
    
    print(f"✓ Données extraites sauvegardées dans : {output_path}")
    return 0


if __name__ == '__main__':
    sys.exit(main())
