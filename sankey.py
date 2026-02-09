#scirpt de génération d'un diagramme de Sankey

#importation des bibliothèques nécessaires
import plotly.graph_objects as go
import pandas as pd
import ast

#extraire le premier élément d'une liste
def safe_extract_first(x):
    try:
        lst = ast.literal_eval(x) if isinstance(x, str) else x
        return lst[0] if isinstance(lst, list) and len(lst) > 0 else None
    except:
        return None

#définir les couleurs par groupe
#les "catégory" sont à définir selon les besoins
def get_color(category):
    if category == 'Terpenoids':
        return 'rgba(0, 139, 139, 0.5)'  # bleu
    elif category == 'Shikimates and Phenylpropanoids':
        return 'rgba(219, 112, 147, 0.5)'  # rose
    elif category == 'Fatty acids':
        return 'rgba(46, 139, 87, 0.5)'  # vert
    else:
        return 'rgba(192, 192, 192, 0.8)'  # gris

#charger les données
df = pd.read_csv(r'chemin_daccès_vers_le_fichier_dannotation.csv', header=None)
df.columns = ['smiles', 'pathway_results', 'superclass_results', 'class_results', 'is_glycoside', 'taxonomy']

#filtre du taxon Y, à définir en fonction (exemple : Cordyline)
df = df[df['taxonomy'] == 'Cordyline']

# Nettoyer les colonnes
for col in ['pathway_results', 'superclass_results', 'class_results']:
    df[col] = df[col].apply(safe_extract_first)

# Supprimer les lignes incomplètes
df = df.dropna(subset=['pathway_results', 'superclass_results', 'class_results'])

#seuil pour affichage : X est la valeur chiffré minimum qui s'affichera
#pour décrire le nombre d'éléments qui définis le lien (à faire varier en fonction)
threshold = 1

# Comptage des liens
count_tax_path = df.groupby(['taxonomy', 'pathway_results']).size().reset_index(name='count')
count_path_super = df.groupby(['pathway_results', 'superclass_results']).size().reset_index(name='count')
count_super_class = df.groupby(['superclass_results', 'class_results']).size().reset_index(name='count')

# Construction des labels enrichis
taxonomy = 'Cordyline'
pathways = sorted(df['pathway_results'].unique())
superclasses = sorted(df['superclass_results'].unique())
classes = sorted(df['class_results'].unique())

label_map = {}
labels = []

# Taxonomy
label_map[taxonomy] = taxonomy
labels.append(taxonomy)

# Pathways
for p in pathways:
    count = count_tax_path[count_tax_path['pathway_results'] == p]['count'].sum()
    name = f"{p} (n={count})" if count > threshold else p
    label_map[p] = name
    labels.append(name)

# Superclasses
for s in superclasses:
    count = count_path_super[count_path_super['superclass_results'] == s]['count'].sum()
    name = f"{s} (n={count})" if count > threshold else s
    label_map[s] = name
    labels.append(name)

# Classes
for c in classes:
    count = count_super_class[count_super_class['class_results'] == c]['count'].sum()
    name = f"{c} (n={count})" if count > threshold else c
    label_map[c] = name
    labels.append(name)

# Indices des labels
label_indices = {label: i for i, label in enumerate(labels)}

# Création des liens
sources, targets, values, colors = [], [], [], []

# taxonomy → pathway
for _, row in count_tax_path.iterrows():
    src = label_indices[label_map[row['taxonomy']]]
    tgt = label_indices[label_map[row['pathway_results']]]
    sources.append(src)
    targets.append(tgt)
    values.append(row['count'])
    colors.append(get_color(row['pathway_results']))

# pathway → superclass
for _, row in count_path_super.iterrows():
    src = label_indices[label_map[row['pathway_results']]]
    tgt = label_indices[label_map[row['superclass_results']]]
    sources.append(src)
    targets.append(tgt)
    values.append(row['count'])
    colors.append(get_color(row['pathway_results']))



# superclass → class
for _, row in count_super_class.iterrows():
    src = label_indices[label_map[row['superclass_results']]]
    tgt = label_indices[label_map[row['class_results']]]
    sources.append(src)
    targets.append(tgt)
    values.append(row['count'])
    colors.append(get_color(row['superclass_results']))


# Créer le diagramme Sankey
fig = go.Figure(data=[go.Sankey(
    node=dict(
        pad=15,
        thickness=20,
        label=labels,
        color='rgba(220, 220, 250, 0.6)'
    ),
    link=dict(
        source=sources,
        target=targets,
        value=values,
        color=colors
    )
)])

# Mise en page
fig.update_layout(
    font_size=20,
    plot_bgcolor='rgba(0,0,0,0)',
    paper_bgcolor='rgba(0,0,0,0)'
)

fig.show()




