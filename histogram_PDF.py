#Script pour tracer les histogrammes des scores de Tanimoto
#et afficher les courbes de distribution bimodales pour les deux molécules de référence


#importation des bibliothèques nécessaires

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.optimize import curve_fit

#données : scores de Tanimoto

#molécule 1 : exemple de scores de tanimoto obtenu avec le script tanimoto_score_results.py
#à renseigner
data1 = np.array([
    0.8243647234678625, 0.8159057437407953, 0.8469230769230769
])

#molécule 2 : exemple de scores de tanimoto obtenu avec le script tanimoto_score_results.py
#à renseigner
data2 = np.array([
    0.8192252510760402, 0.8319027181688126, 0.8393515106853353
])

#tracé des histogrammes

y, x, _ = plt.hist(data1, 100, alpha=0.18, color='green', label='TS molécule 1')
y, x, _ = plt.hist(data2, 100, alpha=0.18, color='blue', label='TS molécule 2')


#définition des fonctions de distribution

#fonction gaussienne simple
def gauss(x, mu, sigma, A):
    return A * np.exp(-(x - mu)**2 / (2 * sigma**2))


#fonction bimodale (somme de deux gaussiennes)
def bimodal(x, mu1, sigma1, A1, mu2, sigma2, A2):
    return gauss(x, mu1, sigma1, A1) + gauss(x, mu2, sigma2, A2)



#ajustement de la distribution bimodale

def get_param(data):

    # Valeurs initiales pour l'ajustement
    expected = (0, 0.2, 250, 1.2, 0.2, 125)

    # Histogramme utilisé pour l'ajustement
    y, x, _ = plt.hist(data, 100, alpha=0.25, color='cornflowerblue')

    # Centre des bins
    x = (x[1:] + x[:-1]) / 2

    # Ajustement de la fonction bimodale
    params, cov = curve_fit(bimodal, x, y, expected)

    # Incertitudes sur les paramètres
    sigma = np.sqrt(np.diag(cov))

    # Axe x pour la courbe ajustée
    x_fit = np.linspace(x.min(), x.max(), 500)

    return x_fit, params, sigma


#ajustement et tracé pour la molécule 1

x_fit, params, sigma = get_param(data1)

plt.plot(
    x_fit,
    bimodal(x_fit, *params),
    color='green',
    alpha=0.5,
    lw=2,
    label='PDF molécule 1'
)

plt.legend()

print(
    pd.DataFrame(
        data={'params': params, 'sigma': sigma},
        index=bimodal.__code__.co_varnames[1:]
    )
)


#ajustement et tracé pour la molécule 2

x_fit, params, sigma = get_param(data2)

plt.plot(
    x_fit,
    bimodal(x_fit, *params),
    color='blue',
    alpha=0.5,
    lw=2,
    label='PDF molécule 2'
)

plt.legend(prop={'size': 8})


#mise en forme finale du graphique et affichage

plt.xlabel('Score de Tanimoto')
plt.ylabel('Nombre aporphines')

print(
    pd.DataFrame(
        data={'params': params, 'sigma': sigma},
        index=bimodal.__code__.co_varnames[1:]
    )
)

plt.savefig('plot_multiplegauss.png', transparent=True, format='png')
plt.show()
