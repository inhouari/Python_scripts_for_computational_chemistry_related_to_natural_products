#filtration des SMILES qui existent en double dans un fichier, élimination des doublons

#importation de la biliothèque nécessaire
import pandas as pd

#lecture du fichier CSV d'entrée
df = pd.read_csv(r'chemin_daccès_du_fichier_a_filtrer_contenant_des_SMILES_doublés.csv')

#suppression des doublons en se basant sur la colonne "SMILES"
df_unique = df.drop_duplicates(subset='SMILES')

#écritur des SMILES uniques dans un nouveau fichier CSV
df_unique.to_csv(r'chemin_daccès_du_fichier_filtré_sans_doublons.csv', index=False)