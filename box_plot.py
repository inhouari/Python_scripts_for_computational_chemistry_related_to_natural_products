#génération de boxplots pour comparer les distributions des scores de Tanimoto
#entre deux molécules annotées par MetWork

#importation des bibliothèques nécessaires
import matplotlib.pyplot as plt
import numpy as np


#molécule 1 : scores de Tanimoto à renseigner à la place de 0.0000
data1 = np.array([0.0000,0.0000])

#molécule 2 : scores de Tanimoto à renseigner à la place de 0.0000
data2 = np.array([0.0000,0.0000])

#Les tableaux data1 et data2 doivent contenir l'ensemble des scores de Tanimoto
#calculés entre chaque molécule annotée et les molécules de référence.

data = [data1, data2]
labels = ['Molécule 1', 'Molécule 2']


#création des boxplots
boxplot_elements = plt.boxplot(
    data,
    labels=labels,
    patch_artist=True,
    showfliers=True
)

#ajout des points individuels (jitter)
couleurs_points = ['mediumseagreen', 'royalblue']

for i in range(len(data)):
    y = data[i]
    x = np.random.normal(i + 1, 0.04, size=len(y))
    plt.scatter(
        x,
        y,
        color=couleurs_points[i],
        alpha=0.5,
        s=20
    )

#mise en couleur des boxplots
couleurs_box = ['mediumseagreen', 'royalblue']
for box, couleur in zip(boxplot_elements['boxes'], couleurs_box):
    box.set_facecolor(couleur)
    box.set_alpha(0.5)

#ajout des moyennes

means = [np.mean(data1), np.mean(data2)]

for i, mean in enumerate(means):
    plt.scatter(
        i + 1,
        mean,
        color='black',
        s=10,
        marker='D',   # losange
        zorder=5,
        label='Moyenne' if i == 0 else ""
    )

#mise en forme du graphique
plt.ylabel('Score de Tanimoto')
plt.title('Distribution des scores de Tanimoto')
plt.ylim(0, 1.02)

plt.legend(frameon=False)

#sauvegarde et affichage
plt.tight_layout()
plt.savefig('boxplot_tanimoto_scores.png', transparent=True, format='png', dpi=300)
plt.show()
