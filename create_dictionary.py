#importation de la bibliothèque nécessaire
import csv

#fichiers à renseigner avec les chemins d'accès appropriés
input_file = "chemin_d'accès_fichier_d'annotation.csv"
output_file_encoded = "chemin_d'accès_fichier_annotation_encodé.csv"
output_file_dict = "chemin_d'accès_fichier_dictionnaire.csv"

#création du dictionnaire d'encodage
d = {}
num = 0

with open(input_file, 'r') as infile:
    lines = infile.readlines()
    for line in lines:
        cols = line.strip().split(',')

        #colonnes à encoder : 1,2,3,5
        for i in [1, 2, 3, 5]:
            text = cols[i].strip()
            if text not in d.values():
                d[str(num)] = text
                num += 1

#réécriture du fichier principal avec des indices

with open(output_file_encoded, 'w') as outfile:
    with open(input_file, 'r') as infile:
        lines = infile.readlines()
        for line in lines:
            cols = line.strip().split(',')

            indices = []
            for i in [1, 2, 3, 5]:
                matches = [k for k, v in d.items() if v == cols[i].strip()]
                indices.append(matches[0] if matches else '')

            #écriture
            outfile.write(
                cols[0] + ",['" + indices[0] + "'],['" + indices[1] + "'],['" +
                indices[2] + "']," + cols[4] + ",['" + indices[3] + "']\n"
            )


#écriture du dictionnaire CSV

with open(output_file_dict, 'w', newline='') as fichier_csv:
    writer = csv.writer(fichier_csv)
    writer.writerow(['numéro', 'texte'])
    for numero, texte in d.items():
        writer.writerow([numero, texte])
