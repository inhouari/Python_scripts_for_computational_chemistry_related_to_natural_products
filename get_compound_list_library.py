#création de bibliothèques spectrales personnalisées issue de LOTUS
#pour : une classe chimique (NPClassifier ou ClassyFire)
#ou une source biologique (famille, genre ou espèce)


#importation des bibliothèques nécessaires
import json #décode les réponses JSON de l'API LOTUS utilisée ci-après
import os #vérifie que le fichier existe localement
from molmass import Formula #calcul la masse monoisotopique d'une formule moléculaire
import urllib3 #fais les requêtes HTTP (récupéré depuis l'API)

#fonction qui interroge l'API LOTUS à partir d'une requête
def get_json(request):
    http = urllib3.PoolManager()
    resp = http.request('GET', 'https://lotus.naturalproducts.net/api/search/simple?query={}'.format(request))
    data = json.loads(resp.data.decode('utf-8'))
    return data

#Les spectres in silico de LOTUS (réalisé via CFM-ID) sont enregistrés localement au format .temp

#fonction pour récupérer un spectre à partir d'un identifiant de composé (définit par LOTUS : exemple LTS0000001, Temporary LOTUS id)
def get_spectrum(compound):
    spectrum = []
    with open(
            r'chemin_daccès_pour_ton_dossier_de_spectres\{}.temp'.format(compound), 'r') as infile:
        lines = infile.readlines()
        for line in lines:
            if line[0].isdigit():
                spectrum.append(line)
    return spectrum

#fonction qui calcul la masse monoisotopique d'une formule moléculaire et y rajoute + 1.0078 pour générer un rapport masse sur charge m/z d'une adduit [M+H]+
def calc_mass(formula):
    f = Formula(formula)
    return f.monoisotopic_mass + 1.0078

#fonction principale qui créée une bibliothèque au format .mgf à partir de la requête
def get_compound_list_library(request):
    data = get_json(request)
    compound_list = []
    with open(r'chemin_daccès_pour_lenregistrement_de_ta_bibliothèque_spectrale\{}.mgf'.format(request), 'w', encoding='utf-8') as outfile:
        print(json.dumps(data, indent=2))
        for i in range(len(data['naturalProducts'])):
            if os.path.exists(r'chemin_daccès_pour_le_dossier_de_spectres\{}.temp'.format(data['naturalProducts'][i]['lotus_id'])):

                """toutes les lignes qui suivent seront écrites pour tous les ions du fichier bibliothèque généré par ce code. 
                Seul les fonctions BEGIN IONS ET END IONS sont essentiels."""

                outfile.write('BEGIN IONS\n')
                outfile.write('Lotus_ID={}\n'.format(data['naturalProducts'][i]['lotus_id']))
                outfile.write('PEPMASS={}\n'.format(calc_mass(data['naturalProducts'][i]['molecular_formula'])))
                outfile.write('SMILES={}\n'.format(data['naturalProducts'][i]['smiles']))
                outfile.write('InChi={}\n'.format(data['naturalProducts'][i]['inchi']))
                outfile.write('Name={}\n'.format(data['naturalProducts'][i]['traditional_name']))
                outfile.write('ORGANISM={}\n'.format(request)) #si la requête est une source biologique
                [outfile.write(line) for line in get_spectrum(data['naturalProducts'][i]['lotus_id'])]
                outfile.write('END IONS\n')
    return compound_list

#X est le nom exacte de la requête que l'on souhaite effectuée.
#elle doit être strictement écrite comme si l'on effectué une demande sur la barre de recherche de LOTUS.

get_compound_list_library('X')
