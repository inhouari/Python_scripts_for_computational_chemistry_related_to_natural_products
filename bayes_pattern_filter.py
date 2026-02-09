#test bayésien de plausibilité d’un motif structural


#importation des bibliothèques nécessaires
import pandas as pd
from rdkit import Chem
import os


#fonction : lit un motif en SMILES et le convertit en SMARTS
def load_motif_smiles(file_path: str) -> str:
    with open(file_path, "r") as f:
        smiles = f.readline().strip()

    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError("SMILES du motif invalide.")

    smarts = Chem.MolToSmarts(mol)
    print(f"[INFO] Motif SMARTS : {smarts}")
    return smarts

#fonction : charge la base LOTUS (colonne SMILES requise)
def load_lotus(file_path: str) -> pd.DataFrame:
    df = pd.read_csv(file_path)
    if "SMILES" not in df.columns:
        raise ValueError("Colonne 'SMILES' absente du fichier LOTUS.")

    print(f"[INFO] {len(df)} molécules chargées.")
    return df

#fonction : filtre les molécules contenant le motif SMARTS
def filter_by_pattern(df: pd.DataFrame, pattern_smarts: str) -> pd.DataFrame:
    pattern = Chem.MolFromSmarts(pattern_smarts)
    if pattern is None:
        raise ValueError("Motif SMARTS invalide.")


    def has_pattern(smiles):
        mol = Chem.MolFromSmiles(smiles)
        return mol.HasSubstructMatch(pattern) if mol else False

    df["match"] = df["SMILES"].apply(has_pattern)
    nb_match = df["match"].sum()

    print(f"[INFO] {nb_match}/{len(df)} molécules avec le motif ({100 * nb_match / len(df):.2f}%).")
    return df

#fonction : calcule P(H|E) par le théorème de Bayes
def compute_bayes_probability(nb_match: int, nb_total: int, P_H: float = 0.5, base_freq: float = 0.1):
    """Calcule P(H|E) par le théorème de Bayes."""
    if nb_total == 0:
        raise ValueError("Nombre total nul.")

    P_E_H = nb_match / nb_total
    P_E = P_E_H + base_freq
    P_H_E = (P_E_H * P_H) / P_E if P_E > 0 else 0

    #affichage des résultats dans la console

    print("[RÉSULTATS BAYES]")
    print(f"P(E|H) = {P_E_H:.4f}")
    print(f"P(H)   = {P_H:.4f}")
    print(f"P(E)   = {P_E:.4f}")
    print(f"P(H|E) = {P_H_E:.4f}")

    return {
        "P(E|H)": P_E_H,
        "P(H)": P_H,
        "P(E)": P_E,
        "P(H|E)": P_H_E
    }


#fonction principale


def main():
    motif_file = r"motifs.smi"
    lotus_file = r"liste_de_SMILES_de_molécules_comparées_au_motif.csv"

    results_dir = r"chemin_daccès_vers_un_dossier\résultats"
    os.makedirs(results_dir, exist_ok=True)

    motif_match_file = os.path.join(results_dir, "motif_matches.csv")
    bayes_result_file = os.path.join(results_dir, "bayes_probabilities.csv")

    print("Démarrage du test bayésien")

    smarts = load_motif_smiles(motif_file)
    lotus_df = load_lotus(lotus_file)

    lotus_df = filter_by_pattern(lotus_df, smarts)
    lotus_df.to_csv(motif_match_file, index=False)

    nb_total = len(lotus_df)
    nb_match = lotus_df["match"].sum()

    results = compute_bayes_probability(nb_match, nb_total, P_H=0.5, base_freq=0.1)
    pd.DataFrame([results]).to_csv(bayes_result_file, index=False)

    print(f"[INFO] Résultats sauvegardés dans {results_dir}")


#exécution

if __name__ == "__main__":
    main()
