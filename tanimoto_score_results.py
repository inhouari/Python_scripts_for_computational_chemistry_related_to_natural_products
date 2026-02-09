#script qui calcule le nombre de molécule dans le fichier,
#le score de tanimoto moyen entre toutes les molécules et la molécule 1 et pareil pour la molécule 2,
#la p-value qui indique si les deux moyennes sont statistiquement différentes,
#les ecarts-types des deux distributions de scores de Tanimoto,
#et l'ensemble des scores de Tanimoto obtenus pour les deux molécules de référence comparées à toutes les autres (cet ensemble de scores vont être récupéré pour tracer un histogramme et des boxplots dans deux autres script)

#importation des bibliothèques nécessaires
import numpy as np
from rdkit import Chem
from rdkit import DataStructs
from scipy.stats import ttest_ind

#ouvrir le fichier contenant les SMILES (fichier .txt) et lire chaque ligne comme une molécule
with open(
        r'liste_de_SMILES_contenant_les_molécules_annotés_à_comparer_en_position_1_et_2.txt') as infile:
    smiles_list = infile.read().splitlines()

#sélection des deux premières molécules de référence à comparer
smiles1 = smiles_list[0]
smiles2 = smiles_list[1]

#affichage du nombre total de molécules dans la liste
smiles = smiles_list[0:1]
print(len(smiles_list))

#initialisation des sommes de score de similarité de Tanimoto
sum1 = 0
sum2 = 0

#initialisation des listes pour stocker les score de similarité de Tanimoto
tanimoto_score1_list = []
tanimoto_score2_list = []



#boucle sur toutes les autres molécules de la liste à partir de la quatrième position (index 3)
for i in range(3, len(smiles_list)):
    #création des objets molécule et empreinte (fingerprint : fp) pour les deux molécules de référence
    mol1 = Chem.MolFromSmiles(smiles1)
    fp1 = Chem.RDKFingerprint(mol1)
    mol2 = Chem.MolFromSmiles(smiles2)
    fp2 = Chem.RDKFingerprint(mol2)


    #création de l'objet molécule et empreinte pour la molécule dans la boucle
    smiles_i = smiles_list[i]
    mol_i = Chem.MolFromSmiles(smiles_i)
    fp_i = Chem.RDKFingerprint(mol_i)

    #calcul des similarités Tanimoto entre chaque molécule de référence et la molécule dans la boucle
    tanimoto_score1 = DataStructs.FingerprintSimilarity(fp1, fp_i)
    tanimoto_score2 = DataStructs.FingerprintSimilarity(fp2, fp_i)


    #stockage des scores dans des liste pour le calcul statistique ultérieur
    tanimoto_score1_list.append(tanimoto_score1)
    tanimoto_score2_list.append(tanimoto_score2)

    #ajout des scores  la somme totale (pour calculer la moyenne ensuite)
    sum1 += tanimoto_score1
    sum2 += tanimoto_score2

#calcul de la moyenne des similiratés Tanimoto pour chaque molécule de référence
average1 = sum1 / (len(smiles_list) - 2)
average2 = sum2 / (len(smiles_list) - 2)

#test de Student t-test) pour comparer les deux distributions de scores
t_stat, p_value = ttest_ind(tanimoto_score1_list, tanimoto_score2_list)

#affichage des résultats
print(f"Score de Tanimoto moyen pour la molécule 1 : {average1:.4f}")
print(f"Score de Tanimoto moyen pour la molécule 2 : {average2:.4f}")
print(f"p-value: {p_value:.8f}")

#interprétation des résultats : p<0,05 indique une différence significative entre les moyennes
if p_value < 0.05:
    print("Les moyennes de TS sont significativement différentes.")
else:
    print("Les moyennes de TS ne sont pas significativement différentes.")

#calcul des écart-types pour les deux distributions de scores
ecart_type_1 = np.std(tanimoto_score1_list)
ecart_type_2 = np.std(tanimoto_score2_list)

#affichage des écart-types
print(f"L'écart-type pour les scores de tanimoto de la molécule 1 vaut : {ecart_type_1:.4f}")
print(f"L'écart-type pour les scores de tanimoto de la molécule 2 vaut : {ecart_type_2:.4f}")


print(tanimoto_score1_list)
print(tanimoto_score2_list)

