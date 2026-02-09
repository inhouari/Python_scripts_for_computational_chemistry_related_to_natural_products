#création d'une liste de SMILES à partir des MSILES renseigné dans un fichier mgf

#importation de la biliothèque nécessaire
import chardet

def extract_smiles_from_mgf(mgf_file, output_file):
    smiles_list = []

    #détection automatique de l'encodage du fichier
    with open(mgf_file, "rb") as f:
        result = chardet.detect(f.read(10000))
    encoding = result["encoding"] if result["encoding"] else "utf-8"

    #lecture du fichier MGF avec encodage détecté
    with open(mgf_file, 'r', encoding=encoding, errors='ignore') as file:
        for line in file:
            if line.startswith("SMILES="):
                smile = line.strip().split("SMILES=", 1)[1]
                smiles_list.append(smile)

    #écriture du fichier de sortie (un SMILES par ligne)
    with open(output_file, 'w', encoding='utf-8') as file:
        for smile in smiles_list:
            file.write(smile + '\n')

    print(f"extraction terminée : {len(smiles_list)} SMILES trouvés.")
    print(f"fichier généré : {output_file}")


#exemple d'utilisation
#fichiers à renseigner avec le chemin d'accès approprié
mgf_file = r'fichier_mgf_avec_SMILES_renseigné.mgf'
output_file = r'fichier_de_sortie_avec_SMILES_extrait.csv'

extract_smiles_from_mgf(mgf_file, output_file)
