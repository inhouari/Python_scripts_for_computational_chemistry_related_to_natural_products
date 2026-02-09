#écriture un fichier csv de tous les SMILES contenu dans le fichier d'export MetGem

#import de la bibliothèque nécessaire 
import pandas as pd

#chemin du fichier d'entrée et de sortie
MetGem_file = r'chemin_daccès_du_fichier_MetGem.csv'
just_SMILES_from_MetGem_file = r'chemin_daccès_du_fichier_SMILES_généré.csv'

#chargement du fichier CSV dans un dataframe pandas
data = pd.read_csv(MetGem_file)

#filtration des lignes avec des SMILES non vides et les copier dans un nouveau dataframe
smiles_column = data['Standard1_smiles'].dropna()

#vérification s'il y a des SMILES à copier
if not smiles_column.empty:
    #création d'un nouveau dataframe avec la colonne SMILES
    new_dataframe = pd.DataFrame({'SMILES': smiles_column})

    #enregistrement des données dans un nouveau fichier CSV
    new_dataframe.to_csv(just_SMILES_from_MetGem_file, index=False)
else:
    print("Aucun SMILES trouvé dans la colonne 'Standard1_smiles'. Aucun fichier n'a été créé.")
