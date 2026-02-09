#input pour mirror_plot.py
#Génère des fichiers CSV à partir de fichiers MGF
#Chaque spectre est associé à un groupe (Standard / Experimental ou autre)
#les CSV contiennent les colonnes : mz, intensity, Group

#importation des bibliothèques nécessaires
import pandas as pd
import os

#fichiers à renseigner avec les chemins d'accès appropriés
standard_mgf_path = "chemin_daccès_vers_standard.mgf"
experimental_mgf_path = "chemin_daccès_vers_experimental.mgf"
output_folder = "chemin_daccès_vers_dossier_de_sortie"

standard_group_name = "Standard"
experimental_group_name = "Experimental"

#lire un fichier MGF
def read_all_spectra_mgf(file_path, group_name):
    """
    Lit un fichier MGF et retourne une liste de DataFrames pandas.
    Chaque DataFrame correspond à un spectre et contient les colonnes :
    'mz', 'intensity', 'Group'
    """
    spectra_data = []
    current_spectrum = {"mz": [], "intensity": [], "Group": []}

    with open(file_path, 'r') as mgf_file:
        for line in mgf_file:
            if line.startswith("BEGIN IONS"):
                if current_spectrum["mz"]:
                    current_spectrum["Group"] = [group_name] * len(current_spectrum["mz"])
                    spectra_data.append(pd.DataFrame(current_spectrum))
                    current_spectrum = {"mz": [], "intensity": [], "Group": []}
            elif line.startswith("END IONS"):
                continue
            else:
                parts = line.strip().split()
                if len(parts) == 2:
                    mz, intensity = map(float, parts)
                    current_spectrum["mz"].append(mz)
                    current_spectrum["intensity"].append(intensity)

    if current_spectrum["mz"]:
        current_spectrum["Group"] = [group_name] * len(current_spectrum["mz"])
        spectra_data.append(pd.DataFrame(current_spectrum))

    return spectra_data

#fusionner et sauvegarder les CSV
def merge_and_save_csv(standard_mgf_path, experimental_mgf_path, output_folder):
    standard_spectra = read_all_spectra_mgf(standard_mgf_path, standard_group_name)
    experimental_spectra = read_all_spectra_mgf(experimental_mgf_path, experimental_group_name)

    if not standard_spectra or not experimental_spectra:
        print("Erreur : Aucun spectre trouvé dans les fichiers MGF.")
        return

    os.makedirs(output_folder, exist_ok=True)

    for idx, (std_spec, exp_spec) in enumerate(zip(standard_spectra, experimental_spectra), start=1):
        combined_spectrum = pd.concat([std_spec, exp_spec], ignore_index=True)
        output_csv_path = os.path.join(output_folder, f"spectrum_{idx}.csv")
        combined_spectrum.to_csv(output_csv_path, index=False)
        print(f"CSV créé : {output_csv_path}")

#exécution de la fonction principale
if __name__ == "__main__":
    merge_and_save_csv(standard_mgf_path, experimental_mgf_path, output_folder)
