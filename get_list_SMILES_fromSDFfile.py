#création d'une liste SMILES à partir des SMILES renseigné dans un fichier SDF

def extract_smiles_from_sdf_simple(sdf_file, output_file):
    with open(sdf_file, 'r') as sdf, open(output_file, 'w') as out_file:
        for line in sdf:
            if line.startswith('> <SMILES>'):  #cherche la ligne SMILES
                next_line = next(sdf).strip()  #récupère la ligne suivante qui contient le SMILES
                out_file.write(next_line + '\n')

#fichier à renseigner avec le chemin d'accès approprié
sdf_file = r'fihcier.sdf'
output_file = r'liste_de_SMILES.csv'

extract_smiles_from_sdf_simple(sdf_file, output_file)
