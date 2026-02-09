#creation d'une bibliothèque spectrale à partir de fichiersmgf et d'un fichier tsv listant les standards

#import des bibliothèques nécessaires
import os
import pandas as pd
import numpy as np
from matchms import Spectrum
from matchms.importing import load_from_mgf
from matchms.exporting import save_as_mgf
import matchms.filtering as ms_filters
from rdkit import Chem
from rdkit.Chem import rdMolDescriptors
from collections import defaultdict

#définition de la fonction pour calculer la différence en ppm entre deux masses
def ppm_diff(mz1, mz2):
    return abs((mz1 - mz2) / mz2) * 1e6

#recherche d’un spectre dont la masse du précurseur est proche (en ppm) d’une masse cible
def find_precursor_with_ppm(spectrums, target_mz, ppm_tolerance=20):
    for spectrum in spectrums:
        mz_precursor = spectrum.get("precursor_mz")
        if mz_precursor is not None and ppm_diff(mz_precursor, target_mz) < ppm_tolerance:
            return spectrum
    return None

#application des filtres standards aux spectres (nettoyage et normalisation)
def peak_processing(spectrum):
    spectrum = ms_filters.default_filters(spectrum)
    spectrum = ms_filters.normalize_intensities(spectrum)
    spectrum = ms_filters.select_by_intensity(spectrum, intensity_from=0.001)
    spectrum = ms_filters.select_by_mz(spectrum, mz_from=10, mz_to=1800)
    return spectrum

#traitement d’un fichier MGF donné pour un précurseur spécifique
def process_mgf_with_precursor(mgf_path, precursor_mz, ppm_tolerance=30):
    if not os.path.exists(mgf_path):
        print(f"️Erreur : fichier {mgf_path} introuvable.")
        return None

    #chargement de tous les spectres du fichier
    spectrums = list(load_from_mgf(mgf_path))

    #recherche du spectre dont le précurseur correspond à la masse cible
    precursor_spectrum = find_precursor_with_ppm(spectrums, target_mz=precursor_mz, ppm_tolerance=ppm_tolerance)

    if precursor_spectrum:
        #nettoyage et normalisation du spectre
        processed_spectrum = peak_processing(precursor_spectrum)

        #sélection des 30 pics les plus intenses
        intensities = processed_spectrum.peaks.intensities
        mz_values = processed_spectrum.peaks.mz
        sorted_indices = np.argsort(intensities)[::-1][:30]
        mz_values_sorted = mz_values[sorted_indices]
        intensities_sorted = intensities[sorted_indices]

        #tri par m/z croissant
        sorted_indices = np.argsort(mz_values_sorted)
        mz_values_sorted = mz_values_sorted[sorted_indices]
        intensities_sorted = intensities_sorted[sorted_indices]

        #création d’un nouveau spectre avec seulement les 30 meilleurs pics
        top_30_spectrum = Spectrum(mz=mz_values_sorted, intensities=intensities_sorted)
        top_30_spectrum.metadata = processed_spectrum.metadata
        return top_30_spectrum
    else:
        return None

#fonction simple pour identifier une anthocyanine via la présence d’un O⁻
def is_anthocyanin(smiles):
    mol = Chem.MolFromSmiles(smiles)
    if mol:
        for atom in mol.GetAtoms():
            if atom.GetSymbol() == "O" and atom.GetFormalCharge() == 1:
                return True
    return False

#calcul de la masse exacte à partir d’un SMILES
def calculate_molecule_mass(smiles):
    try:
        mol = Chem.MolFromSmiles(smiles)
        if mol:
            return rdMolDescriptors.CalcExactMolWt(mol)
        else:
            return None
    except ImportError:
        return None

#sauvegarde des spectres au format MGF avec noms et SMILES ajoutés
def write_mgf_with_extra_name(spectra, output_file):
    with open(output_file, "w") as f:
        for spectrum in spectra:
            f.write("BEGIN IONS\n")
            for key, value in spectrum.metadata.items():
                if value is not None:
                    f.write(f"{key}={value}\n")
            if hasattr(spectrum, "extra_name"):
                f.write(f"Name={spectrum.extra_name}\n")
            if hasattr(spectrum, "extra_smiles"):
                f.write(f"SMILES={spectrum.extra_smiles}\n")
            for mz, intensity in zip(spectrum.peaks.mz, spectrum.peaks.intensities):
                f.write(f"{mz:.6f} {intensity:.6f}\n")
            f.write("END IONS\n\n")

#définition de la fonction principale qui traite tous les fichiers listés dans un fichier TSV unifié
def process_all_from_unified_file(input_folder, output_file, tsv_file, ppm_tolerance=30):
    df = pd.read_csv(tsv_file, sep="\t")

    #vérification que les colonnes nécessaires sont présentes
    sample_columns = [col for col in df.columns if col.startswith("sample_name")]
    if not {"SMILES", "Name"}.issubset(df.columns) or not sample_columns:
        print("Le fichier doit contenir les colonnes 'SMILES', 'Name' et au moins une colonne 'sample_name_XX'.")
        return

    collected_spectra = []
    files_with_spectra = set()
    molecules_with_spectra = set()
    adduct_summary = defaultdict(set)

    #traitement ligne par ligne de chaque molécule
    for _, row in df.iterrows():
        smiles = row["SMILES"]
        molecule_name = row["Name"]
        molecule_mass = calculate_molecule_mass(smiles)
        if molecule_mass is None:
            print(f"Masse non calculée pour SMILES : {smiles}")
            continue

        #détermination des adduits en fonction du type de molécule
        if is_anthocyanin(smiles):
            precursor_mz_list = [molecule_mass]
            adducts = ["[M]+"]
        else:
            precursor_mz_list = [molecule_mass + 1.007825, molecule_mass + 22.98977]  # H+ et Na+
            adducts = ["[M+H]+", "[M+Na]+"]

        #parcours des colonnes de fichiers MGF
        for col in sample_columns:
            mgf_file = row[col]
            if pd.isna(mgf_file):
                continue

            mgf_path = os.path.join(input_folder, mgf_file)
            for precursor_mz, adduct in zip(precursor_mz_list, adducts):
                spectrum = process_mgf_with_precursor(mgf_path, precursor_mz, ppm_tolerance)
                if spectrum:
                    # Ajout des métadonnées et stockage du spectre
                    spectrum.metadata["SMILES"] = smiles
                    spectrum.metadata["compound_name"] = molecule_name
                    spectrum.metadata["adduct"] = adduct
                    spectrum.extra_name = molecule_name
                    spectrum.extra_smiles = smiles
                    collected_spectra.append(spectrum)
                    files_with_spectra.add(mgf_file)
                    molecules_with_spectra.add(molecule_name)
                    adduct_summary[molecule_name].add(adduct)
                    print(f"Spectre récupéré pour {molecule_name} depuis {mgf_file} avec adduit {adduct}")

    #sauvegarde finale des spectres collectés
    if collected_spectra:
        save_as_mgf(collected_spectra, output_file)
        print(f"\nTous les spectres ont été sauvegardés dans {output_file}")

        output_file_with_name = output_file.replace(".mgf", "_with_Name.mgf")
        write_mgf_with_extra_name(collected_spectra, output_file_with_name)
        print(f"Fichier avec champ 'Name' et 'SMILES' ajouté : {output_file_with_name}")
    else:
        print("\nAucun spectre à sauvegarder.")


    print(f"\nFichiers MGF utilisés : {len(files_with_spectra)}")
    print("Molécules représentées et leurs adduits :")
    for molecule in sorted(adduct_summary.keys()):
        adducts_str = ", ".join(sorted(adduct_summary[molecule]))
        print(f" - {molecule} : {adducts_str}")


#les fichiers d'entrée et de sortie
input_folder = r"chemin_daccès_du_dossier_de_mgf\dossier"
output_file = r"chemin_daccès_de_la_bibliothèque_spectrale_créée.mgf"
tsv_file = r"chemin_daccès_des_noms_de_fichier_associé_et_des_noms_de_standards.tsv"

#lancement du traitement
process_all_from_unified_file(input_folder, output_file, tsv_file, ppm_tolerance=30)
