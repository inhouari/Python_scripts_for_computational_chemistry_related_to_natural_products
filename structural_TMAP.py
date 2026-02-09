#générer une TMAP colorée à partir d'un CSV contenant SMILES et annotations.
#les annotations peuvent être pathway, superclass, taxon ou autre.
#fichiers de sortie : TMAP et légende en svg.

#importation des bibliothèques nécessaires
import pickle
import tmap as tm #disponible que pour python 3.7
import pandas as pd
from rdkit.Chem import AllChem
from mhfp.encoder import MHFPEncoder #disponible que pour python 3.7
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D

#PARAMÈTRES UTILISATEUR
chemin_csv_principal = "chemin_daccès_pour_le_fichier_dannotations_encodé.csv"
chemin_csv_dict = "chemin_daccès_pour_le_dictionnaire_numéro_texte.csv"

colonne_annotation = "['0']"  # ex: pathway_results
colonne_smiles = "SMILES"

#labels à mettre en avant pour la visualisation (exemble de label de pathway_results ici)
interesting_informations = [
    "Shikimates and Phenylpropanoids",
    "Alkaloids",
    "Terpenoids"
]

#couleurs associées aux labels (les couleurs peuvent être rensignées en rgba, en hexadécimal, ou en couleur reconnue par matplotlib par exemple)
custom_color_mapping = {
    "Shikimates and Phenylpropanoids": "#D8BFD8",
    "Alkaloids": "#FA8072",
    "Terpenoids": "#20B2AA",
    "Autres informations": "#808080"
}

#noms des fichiers de sortie
titre_tmap = "TMAP.svg"
titre_legend = "TMAP_legend.svg"

#récupérer le nom depuis le numéro
def get_name(number):
    """
    Convertit un identifiant numérique en annotation textuelle
    à partir d'un CSV dictionnaire numéro -> texte.
    """
    with open(chemin_csv_dict, 'r') as infile:
        name = "Not defined"
        for line in infile:
            if number.replace("'", "") == line.split(',')[0]:
                name = line.split(',')[1].strip()
                break
    return name

#catégoriser les annotations
def categorize_informations(information, interesting_informations):
    """
    Classe les annotations dans des catégories intéressantes
    ou dans "Autres informations".
    """
    if information in interesting_informations:
        return information
    else:
        return "Autres informations" #titre de autre à renseigner par l'utilisateur, car il apparait aussi dans la légende

#génération du TMAP
def main():
    #ecture du fichier CSV principal
    df = pd.read_csv(chemin_csv_principal, sep=",")

    #nettoyage et décodage de la colonne d'annotation
    column_csv = df[colonne_annotation].copy()
    column_csv_clean = column_csv.str.replace(r"[\[\]']", "", regex=True).apply(get_name)

    #catégorisation des annotations
    df["Annotation"] = column_csv_clean.apply(
        lambda x: categorize_informations(x, interesting_informations)
    )

    #couleurs pour la TMAP
    unique_annotations = df["Annotation"].unique()
    color_mapping = {ann: custom_color_mapping.get(ann, "#808080") for ann in unique_annotations}

    #encodage MHFP + LSHForest
    enc = MHFPEncoder(1024)
    lf = tm.LSHForest(1024, 64)

    fps, hac, c_frac, ring_atom_frac, largest_ring_size = [], [], [], [], []
    processed_annotations = []

    for i, row in df.iterrows():
        if i != 0 and i % 1000 == 0:
            print(f"{100 * i / len(df):.1f}% traité")

        mol = AllChem.MolFromSmiles(row[colonne_smiles])
        if mol is None:
            continue

        size = mol.GetNumHeavyAtoms()
        if size == 0:
            continue

        atoms = mol.GetAtoms()
        n_c = sum(1 for a in atoms if a.GetSymbol().lower() == "c")
        n_ring_atoms = sum(1 for a in atoms if a.IsInRing())

        hac.append(size)
        c_frac.append(n_c / size)
        ring_atom_frac.append(n_ring_atoms / size)

        sssr = AllChem.GetSymmSSSR(mol)
        largest_ring_size.append(max(len(s) for s in sssr) if len(sssr) > 0 else 0)

        fps.append(tm.VectorUint(enc.encode_mol(mol)))
        processed_annotations.append(row["Annotation"])

    lf.batch_add(fps)
    lf.index()
    lf.store("lf.dat")

    with open("props.pickle", "wb+") as f:
        pickle.dump((hac, c_frac, ring_atom_frac, largest_ring_size),
                    f, protocol=pickle.HIGHEST_PROTOCOL)

    #layout TMAP
    cfg = tm.LayoutConfiguration()
    cfg.node_size = 1 / 26
    cfg.mmm_repeats = 2
    cfg.sl_extra_scaling_steps = 30
    cfg.k = 30
    cfg.sl_scaling_type = tm.RelativeToAvgLength

    x, y, s, t, _ = tm.layout_from_lsh_forest(lf, cfg)

    #tracé de la TMAP
    fig, ax = plt.subplots(figsize=(6, 6))

    #tracer les arêtes
    for i_edge in range(len(s)):
        ax.plot([x[s[i_edge]], x[t[i_edge]]],
                [y[s[i_edge]], y[t[i_edge]]],
                color="gray", linewidth=0.5, alpha=1.0, zorder=1)

    #tracer les nœuds
    node_colors = [color_mapping[p] for p in processed_annotations]
    ax.scatter(x, y, c=node_colors, s=30, zorder=2)

    ax.axis("off")
    plt.tight_layout()
    fig.savefig(titre_tmap, transparent=True)

    #génération de la légende
    legend_elements = [
        Line2D([], [], marker='o', color='w', label=label,
               markerfacecolor=color, markersize=8)
        for label, color in color_mapping.items()
    ]

    fig_legend = plt.figure()
    plt.legend(handles=legend_elements,
               title='titre de la légende à renseigner',
               prop={'size': 12},
               title_fontsize=12,
               frameon=False,
               markerscale=2.0)
    plt.axis('off')
    plt.tight_layout()
    fig_legend.savefig(titre_legend, transparent=True)

#exécution de la fonction principale
if __name__ == "__main__":
    main()
