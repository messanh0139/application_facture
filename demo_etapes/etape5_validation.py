"""ETAPE 5 : VALIDATION DE DONNEES"""

import os
import sys
import re


def valider_numero_facture(numero):
    if numero and len(numero) >= 3:
        return True
    return False


def valider_date(date):
    if not date:
        return False
    pattern = r'\d{2}[/\-]\d{2}[/\-]\d{2,4}'
    return bool(re.match(pattern, date))


def valider_fournisseur(fournisseur):
    if fournisseur and len(fournisseur) >= 3:
        return True
    return False


def valider_montant_ht(montant_ht):
    if montant_ht is not None and montant_ht > 0:
        return True
    return False


def valider_tva(tva):
    if tva and isinstance(tva, dict):
        if 'taux' in tva and 'montant' in tva:
            if 0 <= tva['taux'] <= 100 and tva['montant'] >= 0:
                return True
    return False


def valider_montant_ttc(montant_ttc):
    if montant_ttc is not None and montant_ttc > 0:
        return True
    return False


def valider_coherence_montants(montant_ht, tva, montant_ttc):
    if montant_ht is None or tva is None or montant_ttc is None:
        return False
    
    if not isinstance(tva, dict) or 'montant' not in tva:
        return False
    
    calcul_ttc = montant_ht + tva['montant']
    ecart = abs(calcul_ttc - montant_ttc)
    tolerance = 0.02
    
    return ecart <= tolerance


def calculer_score_qualite(validations):
    score = 0
    max_score = 0
    
    poids = {
        'numero_facture': 10,
        'date': 15,
        'fournisseur': 15,
        'montant_ht': 20,
        'tva': 20,
        'montant_ttc': 20
    }
    
    for champ, valide in validations.items():
        if champ in poids:
            max_score += poids[champ]
            if valide:
                score += poids[champ]
    
    if max_score > 0:
        return (score / max_score) * 100
    return 0


def valider_donnees(donnees):
    validations = {
        'numero_facture': valider_numero_facture(donnees.get('numero_facture')),
        'date': valider_date(donnees.get('date')),
        'fournisseur': valider_fournisseur(donnees.get('fournisseur')),
        'montant_ht': valider_montant_ht(donnees.get('montant_ht')),
        'tva': valider_tva(donnees.get('tva')),
        'montant_ttc': valider_montant_ttc(donnees.get('montant_ttc'))
    }
    
    coherence = valider_coherence_montants(
        donnees.get('montant_ht'),
        donnees.get('tva'),
        donnees.get('montant_ttc')
    )
    
    validations['coherence_montants'] = coherence
    score = calculer_score_qualite(validations)
    
    return validations, score


def main():
    if len(sys.argv) < 2:
        sys.exit(1)
    
    donnees_path = sys.argv[1]
    
    if not os.path.exists(donnees_path):
        sys.exit(1)
    
    donnees = {}
    with open(donnees_path, 'r', encoding='utf-8') as f:
        for ligne in f:
            if ':' in ligne:
                key, value = ligne.split(':', 1)
                key = key.strip()
                value = value.strip()
                
                if value == 'None':
                    donnees[key] = None
                elif key in ['montant_ht', 'montant_ttc']:
                    donnees[key] = float(value) if value != 'None' else None
                elif key == 'tva':
                    if value.startswith('{'):
                        import ast
                        donnees[key] = ast.literal_eval(value)
                    else:
                        donnees[key] = None
                else:
                    donnees[key] = value
    
    validations, score = valider_donnees(donnees)
    
    output_path = 'output/etape5_validation.txt'
    os.makedirs('output', exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(f"Score de qualite: {score:.2f}%\n\n")
        for champ, valide in validations.items():
            statut = "VALIDE" if valide else "INVALIDE"
            f.write(f"{champ}: {statut}\n")
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
