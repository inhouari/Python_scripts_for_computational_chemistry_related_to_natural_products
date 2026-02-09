#ce script permet de convertir les intensités absolues d'un spectre MS au format mgf
#en intensités relatives, en normalisant l'intensité à 1000 le pice le plus intense de chaque spectre

#importation de la bibliothèque nécessaire
import re

#paramètres utilisateur
input_file = "chemin_daccès_du_spectre_original.mgf"
output_file = "chemin_daccès_du_spectre_normalisé.mgf"

def convert_to_relative_intensity(input_file, output_file):
    inside_block = False
    block_lines = []
    mz_intensity_pairs = []
    output_lines = []

    with open(input_file, 'r') as infile:
        lines = infile.readlines()

    for line in lines:
        stripped = line.strip()
        if stripped == "BEGIN IONS":
            inside_block = True
            block_lines = [line]
            mz_intensity_pairs = []
        elif stripped == "END IONS":
            max_intensity = max(i for _, i in mz_intensity_pairs) if mz_intensity_pairs else 1.0
            for l in block_lines:
                match = re.match(r'^(\d+\.\d+)\s+(\d+(\.\d+)?([eE][+-]?\d+)?)$', l.strip())
                if match:
                    mz = float(match.group(1))
                    intensity = float(match.group(2))
                    norm_intensity = (intensity / max_intensity) * 1000.0
                    output_lines.append(f"{mz:.6f} {norm_intensity:.1f}\n")
                else:
                    output_lines.append(l)
            output_lines.append(line)  # END IONS
            inside_block = False
        elif inside_block:
            match = re.match(r'^(\d+\.\d+)\s+(\d+(\.\d+)?([eE][+-]?\d+)?)$', stripped)
            if match:
                mz_intensity_pairs.append((float(match.group(1)), float(match.group(2))))
            block_lines.append(line)
        else:
            output_lines.append(line)

    with open(output_file, 'w') as outfile:
        outfile.writelines(output_lines)

if __name__ == "__main__":
    convert_to_relative_intensity(input_file, output_file)
