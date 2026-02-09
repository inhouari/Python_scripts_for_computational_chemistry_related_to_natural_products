#permet le retrait des crochets et des guillemets qui encadrent les taxons du fichier d'annotation

#importation de la biliothèque nécessaire
import csv

#définition d'une fonction qui néttoie les données en retirant les crochets et les guillements
def clean_data(text):
    text = text.replace('[', '').replace(']', '')  # Remove square brackets
    text = text.replace("'", '')  # Remove apostrophes
    return text

#chemin des fichiers d'entrée et de sortie au format CSV
input_file = r'chemin_daccès_du_fichier_dannotation.csv'
output_file = r'chemin_daccès_du_fichier_dannotation_sans_les_crochets_et_les_guillemets.csv'

#lecture et écriture des fichiers CSV
with open(input_file, 'r', newline='') as csv_input, open(output_file, 'w', newline='') as csv_output:
    csv_reader = csv.reader(csv_input)
    csv_writer = csv.writer(csv_output)

    for row in csv_reader:
        cleaned_row = [clean_data(column) for column in row]
        csv_writer.writerow(cleaned_row)

print("Completed. Square brackets and apostrophes have been removed, and the data has been saved to", output_file)
