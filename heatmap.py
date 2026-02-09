#creation d'une heatmap

#importation des bibliothèques nécessaires
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm

#chemin du fichier CSV à renseigner
csv_file = r'tableau.csv'

#lire le CSV
df = pd.read_csv(csv_file)

#créer la matrice binaire (pivot table)
matrix = pd.crosstab(df['Espèces d\'arbre'], df['Parties de l\'arbre']) #exemple

#calculer le nombre de parties pour chaque espèce
row_sums = matrix.sum(axis=1)

#créer une matrice où chaque cellule = nombre total de parties pour l'espèce si présente, 0 sinon
matrix_colored = matrix.copy().astype(int)
for species in matrix.index:
    n_parts = row_sums[species]
    matrix_colored.loc[species] = matrix.loc[species] * n_parts

#palette pastel RGBA : 0 = gris très clair, 1 = vert pastel, 2 = bleu pastel, 3 = bleu-vert
colors = [
    (0.95, 0.95, 0.95, 1),
    (0.76, 0.92, 0.76, 1),
    (0.68, 0.85, 0.90, 1),
    (0.0, 0.608, 0.580, 1)
]
cmap = ListedColormap(colors)

#normalisation pour entiers 0,1,2,3
norm = BoundaryNorm(boundaries=[-0.5,0.5,1.5,2.5,3.5], ncolors=4)

#taille de la figure
num_cols = len(matrix.columns)
num_rows = len(matrix.index)
cell_width = 0.6
cell_height = 0.3
fig, ax = plt.subplots(figsize=(num_cols*cell_width, num_rows*cell_height + 1))

#rendre le fond de la figure et des axes transparent
fig.patch.set_alpha(0)   # fond de la figure
ax.patch.set_alpha(0)    # fond des axes

# Heatmap
sns.heatmap(
    matrix_colored,
    cmap=cmap,
    norm=norm,
    cbar=True,
    cbar_kws={"ticks":[0,1,2,3]},
    linewidths=0,
    linecolor=None,
    annot=False,
    square=False,
    xticklabels=True,
    yticklabels=True,
    ax=ax
)

# Supprimer titre et labels des axes
ax.set_title("")
ax.set_xlabel("")
ax.set_ylabel("")

# Ajuster les ticks
plt.xticks(rotation=45, ha='right', fontsize=7.5)
plt.yticks(rotation=0, fontsize=7.5)

# Ajuster les marges
plt.tight_layout(pad=2.0, h_pad=2.0, rect=[0, 0.1, 1, 0.95])

plt.show()
