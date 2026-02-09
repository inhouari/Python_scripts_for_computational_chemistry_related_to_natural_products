#générer un fichier d'annotation

#importation des bibliothèques nécessaires
import csv
import requests
import urllib.parse  # Pour encoder les SMILES dans l'URL
from tqdm import tqdm  # Pour afficher une barre de progression dans le terminal

#url de l'API NPClassifier
url = 'https://npclassifier.ucsd.edu'


#définition de la fonction qui opère la classification d'un SMILES via l'API NPClassifier
def classify_smiles(smiles):
    encoded_smiles = urllib.parse.quote(smiles, safe='')  # Encodage des caractères spéciaux du SMILES pour l'URL
    try:
        r = requests.get(f'{url}/classify?smiles={encoded_smiles}')
        r.raise_for_status()  # Lève une exception si la réponse HTTP n’est pas 200 (succès)
        response = r.json()

        # Extraction des résultats, ou 'N' si la clé n’est pas présente
        pathway_results = response.get('pathway_results', 'N')
        superclass_results = response.get('superclass_results', 'N')
        class_results = response.get('class_results', 'N')
        isglycoside = response.get('isglycoside', 'N')

        return pathway_results, superclass_results, class_results, isglycoside

    except requests.exceptions.RequestException as e:
        print(f"Erreur lors de la classification des SMILES {smiles} : {e}")
        return 'N', 'N', 'N', 'N'  # Retourne 'N' en cas d'erreur


#définition de la fonction qui opère l'extraction du taxon (nom de l'organisme) à partir d’un fichier MGF
def extract_taxon_from_mgf(mgf_file, smiles):
    taxon = 'N'  # Valeur par défaut
    try:
        with open(mgf_file, 'r', encoding='utf-8') as mgf:
            mgf_data = mgf.readlines()
            num_lines = len(mgf_data)
            for i in range(num_lines):
                line = mgf_data[i]
                if line.startswith('SMILES=') and smiles in line:
                    # Recherche de la ligne "ORGANISM=" dans les 3 lignes suivantes
                    for j in range(i + 1, min(i + 4, num_lines)):
                        taxon_line = mgf_data[j]
                        if taxon_line.startswith('ORGANISM='):
                            taxon = taxon_line.split('=')[1].strip()
                            break
                    break
    except FileNotFoundError:
        print(f"Erreur : fichier MGF introuvable -> {mgf_file}")
    except Exception as e:
        print(f"Erreur lors de l'extraction du taxon pour {smiles} : {e}")

    return taxon


#les fichiers d'entrée et de sortie
input_file = r'chemin_daccès_vers_liste_de_SMILES.csv'
mgf_file = r'chemin_daccès_du_mgf_avec_taxon_renseigné'
output_file = r'chemin_daccès_pour_enregistrer_le_fichier_dannotation.csv'


#traitement du fichier CSV en entrée et écriture des résultats dans un nouveau fichier
try:
    #compter le nombre de lignes du fichier d’entrée (sauf en-tête) pour la barre de progression
    with open(input_file, 'r', encoding='utf-8') as infile:
        total_lines = sum(1 for _ in infile) - 1  # -1 pour exclure l'en-tête

    #lecture du fichier CSV d’entrée et préparation du fichier de sortie
    with open(input_file, 'r', encoding='utf-8') as infile, open(output_file, 'w', newline='', encoding='utf-8') as outfile:
        reader = csv.DictReader(infile)
        fieldnames = reader.fieldnames + ['pathway_results', 'superclass_results', 'class_results', 'isglycoside', 'taxonomy']
        writer = csv.DictWriter(outfile, fieldnames=fieldnames)
        writer.writeheader()

        #initialisation de la barre de progression
        with tqdm(total=total_lines, desc="Traitement des SMILES", unit="smiles") as pbar:
            for row in reader:
                #récupération du SMILES pour chaque ligne
                smiles = row.get('SMILES', '').strip()
                if smiles:
                    #appel à NPClassifier pour annoter le SMILES
                    pathway_results, superclass_results, class_results, isglycoside = classify_smiles(smiles)

                    #recherche du taxon associé à ce SMILES dans le fichier MGF
                    taxon = extract_taxon_from_mgf(mgf_file, smiles)

                    #ajout d'informations supplémentaires par ligne
                    row.update({
                        'pathway_results': pathway_results,
                        'superclass_results': superclass_results,
                        'class_results': class_results,
                        'isglycoside': isglycoside,
                        'taxonomy': taxon
                    })
                    writer.writerow(row)  #écriture de la ligne enrichie dans le fichier de sortie

                #mise à jour de la barre de progression
                pbar.update(1)

#gestion des erreurs globales
except FileNotFoundError:
    print(f"Erreur : fichier CSV introuvable -> {input_file}")
except Exception as e:
    print(f"Erreur inattendue : {e}")
