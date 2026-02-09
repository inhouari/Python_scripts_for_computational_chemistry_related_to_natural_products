#fusion de bibliothèques mgf

#import de la biliothèque nécessaire
import glob

#ouverture du dossier contenant les mgf a fusionner et création du fichier mgf final
with open(r'chemin_daccès_du_fichier_mgf_généré.mgf', "w", encoding="utf8") as outfile:
    fileList = glob.glob(r'chemin_daccès_du_dossier_contenant_les_fichiers_mgf_a_fusionner\*.*')
    for file in fileList:

        with open(file, errors="ignore") as infile:
            for line in infile:
                outfile.write(line)

            outfile.write("\n")