#génération d’un chordplot (Chord Diagram) avec d3blocks à partir d’un CSV d’annotations


#chemin du CSV d’entrée (mets ton chemin ici)
INPUT_CSV = r"fichier_d_annotation.csv"

#colonnes à relier dans le chordplot
SOURCE_COLUMN = "taxonomy"         # ex. taxonomy
TARGET_COLUMN = "pathway_results"  # ex. pathway_results (ou superclass_results, class_results...)

#sortie HTML
OUTPUT_HTML = "chord_diagram.html"

#remplacements de libellés (pour raccourcir des catégories trop longues)
#format : {"Ancien libellé": "Nouveau libellé"}
REPLACE_TARGET_LABELS = {
    "Shikimates and Phenylpropanoids": "Shikimates"
}

#couleurs (optionnel)
#mets uniquement ce que tu veux forcer. Le reste utilisera la palette d3blocks.
NODE_COLORS = {
    # --- Cibles (ex: pathways) ---
    "Shikimates": "#d8bfd8",
    "Alkaloids": "#fa8072",
    "Terpenoids": "#20b2aa",

    # Catégories qu’on veut rendre grises (ex)
    "Fatty acids": "#808080",
    "Polyketides": "#808080",
    "Amino acids and Peptides": "#808080",
    "Carbohydrates": "#808080",
    "N": "#808080",

    # --- Sources (ex: taxonomies) ---
    "Fabaceae": "#808080",
    "Annonaceae": "#808080",
    "Solanaceae": "#808080",
    "Anacardiaceae": "#808080",
    "Apocynaceae": "#808080",
    "Bignoniaceae": "#808080",
    "Burseraceae": "#808080",
    "Calophyllaceae": "#808080",
    "Celastraceae": "#808080",
    "Chrysobalanaceae": "#808080",
    "Clusiaceae": "#808080",
    "Convolvulaceae": "#808080",
    "Euphorbiaceae": "#808080",
    "Lauraceae": "#808080",
    "Linaceae": "#808080",
    "Malpighiaceae": "#808080",
    "Malvaceae": "#808080",
    "Meliaceae": "#808080",
    "Moraceae": "#808080",
    "Piperaceae": "#808080",
    "Salicaceae": "#808080",
    "Sapindaceae": "#808080",
    "Siparunaceae": "#808080",
}

#apparence générale
NODE_OPACITY = 0.7
NODE_CMAP = "tab20"

#edges : coloration et opacité (d3blocks)
EDGE_COLOR_MODE = "target"   # 'target' = couleur selon la cible
EDGE_OPACITY_MODE = "source" # 'source' = opacité selon la source

#importation des bibliothèques nécessaires
import os
import pandas as pd
from d3blocks import D3Blocks


def _check_columns(df: pd.DataFrame, required: list[str]) -> None:
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(
            f"Colonnes manquantes dans le CSV: {missing}\n"
            f"Colonnes disponibles: {list(df.columns)}"
        )


def _clean_labels(df: pd.DataFrame, target_col: str, replacements: dict) -> pd.DataFrame:
    #remplace uniquement dans la colonne cible
    if replacements:
        df[target_col] = df[target_col].replace(replacements)
    return df


def build_weights(df: pd.DataFrame, source_col: str, target_col: str) -> pd.DataFrame:
    """
    construit un DataFrame au format attendu par d3blocks (source, target, weight),
    où weight = nombre de lignes partageant (source, target).
    """
    #compte les occurrences par couple
    counts = (
        df.groupby([source_col, target_col])
          .size()
          .reset_index(name="weight")
    )
    counts = counts.rename(columns={source_col: "source", target_col: "target"})
    return counts


def apply_node_colors(d3: D3Blocks, node_colors: dict) -> None:
    """
    applique des couleurs à certains nœuds si présents.
    """
    if not node_colors:
        return

    for node_name, hex_color in node_colors.items():
        node = d3.node_properties.get(node_name)
        if node is not None:
            node["color"] = hex_color


def main() -> None:
    if not os.path.exists(INPUT_CSV):
        raise FileNotFoundError(
            f"Fichier introuvable: {INPUT_CSV}\n"
            "Mets le bon chemin dans INPUT_CSV (section CONFIG)."
        )

    df = pd.read_csv(INPUT_CSV)
    _check_columns(df, [SOURCE_COLUMN, TARGET_COLUMN])

    #nettoyage simple des labels (facultatif)
    df = _clean_labels(df, TARGET_COLUMN, REPLACE_TARGET_LABELS)

    #sécurité : éviter les NaN
    df = df.dropna(subset=[SOURCE_COLUMN, TARGET_COLUMN])

    #construire le DataFrame source/target/weight
    chord_df = build_weights(df, SOURCE_COLUMN, TARGET_COLUMN)

    #optionnel : supprimer les liens de poids 0 (normalement impossible ici)
    chord_df = chord_df[chord_df["weight"] > 0].copy()

    if chord_df.empty:
        raise ValueError(
            "Aucun lien à afficher (chord_df vide). "
            "Vérifie les colonnes et le contenu du CSV."
        )

    print(f"[INFO] Liens (source-target) : {len(chord_df)}")
    print(f"[INFO] Sources uniques : {chord_df['source'].nunique()}")
    print(f"[INFO] Cibles uniques  : {chord_df['target'].nunique()}")

    #initialiser d3blocks
    d3 = D3Blocks(chart="Chord", frame=False)

    #propriétés des nœuds
    d3.set_node_properties(chord_df, opacity=NODE_OPACITY, cmap=NODE_CMAP)

    #couleurs personnalisées (si définies)
    apply_node_colors(d3, NODE_COLORS)

    #propriétés des liens
    d3.set_edge_properties(chord_df, color=EDGE_COLOR_MODE, opacity=EDGE_OPACITY_MODE)

    #générer le HTML
    d3.show(filepath=OUTPUT_HTML)
    print(f"[INFO] Chordplot généré : {OUTPUT_HTML}")


if __name__ == "__main__":
    main()
