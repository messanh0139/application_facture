"""ETAPE 6 : EXPORT DE DONNEES"""

import os
import sys
import json
import csv


def exporter_json(donnees, validations, score, output_path='output/etape6_facture.json'):
    export = {
        'facture': donnees,
        'validation': {
            'score_qualite': score,
            'champs_valides': validations
        }
    }
    
    output_dir = os.path.dirname(output_path)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(export, f, ensure_ascii=False, indent=2)


def exporter_csv(donnees, output_path='output/etape6_facture.csv'):
    output_dir = os.path.dirname(output_path)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
    
    with open(output_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['Champ', 'Valeur'])
        
        for key, value in donnees.items():
            if isinstance(value, dict):
                value = json.dumps(value, ensure_ascii=False)
            writer.writerow([key, value])


def exporter_texte(donnees, validations, score, output_path='output/etape6_facture.txt'):
    output_dir = os.path.dirname(output_path)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("FACTURE EXTRAITE\n")
        f.write("=" * 50 + "\n\n")
        
        f.write("DONNEES:\n")
        f.write("-" * 50 + "\n")
        for key, value in donnees.items():
            f.write(f"{key}: {value}\n")
        
        f.write("\n")
        f.write("VALIDATION:\n")
        f.write("-" * 50 + "\n")
        f.write(f"Score de qualite: {score:.2f}%\n\n")
        
        for champ, valide in validations.items():
            statut = "VALIDE" if valide else "INVALIDE"
            f.write(f"{champ}: {statut}\n")


def main():
    if len(sys.argv) < 3:
        sys.exit(1)
    
    donnees_path = sys.argv[1]
    validation_path = sys.argv[2]
    
    if not os.path.exists(donnees_path):
        sys.exit(1)
    
    if not os.path.exists(validation_path):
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
    
    validations = {}
    score = 0.0
    with open(validation_path, 'r', encoding='utf-8') as f:
        for ligne in f:
            if 'Score de qualite:' in ligne:
                score = float(ligne.split(':')[1].strip().replace('%', ''))
            elif ':' in ligne and ligne.strip():
                key, value = ligne.split(':', 1)
                key = key.strip()
                value = value.strip()
                validations[key] = (value == 'VALIDE')
    
    exporter_json(donnees, validations, score)
    exporter_csv(donnees)
    exporter_texte(donnees, validations, score)
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
