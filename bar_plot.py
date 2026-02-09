#génération d'un graphique en barres pour comparer les effectifs annotés/rapportés de classes chimiques

#importation des bibliothèques nécessaires
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

#charger les fichiers CSV contenant les annotations et les familles issues de la littérature
annotations_df = pd.read_csv(r'liste_de_SMILES_des_composés_annotés.csv')
literature_df = pd.read_csv(r'liste_de_smiles_des_composés_de_la_littérature.csv')

#définir les classes chimiques d’intérêt à représenter dans le graphique
categories_of_interest = ["Flavonols", "Flavones", "Isoquinoline alkaloids", "Neolignans", "Iridoids monoterpenoids", "Oleanane triterpenoids"]

#créer un dictionnaire pour stocker les effectifs (annotations et littérature) par classe
category_counts = {'Category': [], 'Annotations': [], 'Literature': []}

#pour chaque classe chimique d’intérêt, compter le nombre de composés présents dans les deux jeux de données
for category in categories_of_interest:
    annotations_count = len(annotations_df[annotations_df['class_results'] == category])
    literature_count = len(literature_df[literature_df['class_results'] == category])

    #ajouter les résultats au dictionnaire
    category_counts['Category'].append(category)
    category_counts['Annotations'].append(annotations_count)
    category_counts['Literature'].append(literature_count)

#convertir le dictionnaire en DataFrame pour faciliter la visualisation
category_counts_df = pd.DataFrame(category_counts)

#définir les couleurs pour les différentes classes (les mêmes pour annotations et littérature)
colors = ['thistle', 'thistle', 'salmon', 'LightSeaGreen', 'LightSeaGreen', 'LightSeaGreen']

#définir les opacités pour différencier annotations (plus opaques) et littérature (plus transparente)
opacity_annotated = 0.8
opacity_reported = 0.4

#définir la taille de la figure (largeur x hauteur)
plt.figure(figsize=(8, 4))

bar_width = 0.35  # Largeur des barres
index = np.arange(len(category_counts_df))  # Position des barres sur l’axe des x

#tracer les barres pour chaque classe
for i, color in enumerate(colors):
    # Barre pour les annotations
    bars_annotations = plt.bar(index[i], category_counts_df['Annotations'][i], bar_width, alpha=opacity_annotated, color=color)
    # Barre pour la littérature (empilée au dessus de celle des annotations)
    bars_literature = plt.bar(index[i], category_counts_df['Literature'][i], bar_width, alpha=opacity_reported, color=color, bottom=category_counts_df['Annotations'][i])

#appliquer une échelle logarithmique symétrique sur l’axe des y pour mieux visualiser les petites valeurs
plt.yscale("symlog")

#ajuster les marges de la figure pour éviter que les étiquettes ou la légende ne soient coupées
plt.subplots_adjust(left=0.1, right=0.9, top=0.9, bottom=0.4)

#ajouter un titre au graphique
plt.title("Selected chemical classes")

#définir les étiquettes sur l’axe des x avec une rotation pour une meilleure lisibilité
index = category_counts_df['Category']
plt.xticks(np.arange(len(categories_of_interest)), categories_of_interest, rotation=45)

#rendre le fond du graphique transparent
plt.gca().set_facecolor('none')

#réduire la taille des étiquettes des axes pour une meilleure visibilité dans les petites figures
plt.tick_params(axis='both', labelsize=6)

#enregistrer la figure au format SVG avec un fond transparent
plt.savefig('barplot_families_classreultsreportedannotated.svg', transparent=True)

#afficher la figure à l’écran
plt.show()
