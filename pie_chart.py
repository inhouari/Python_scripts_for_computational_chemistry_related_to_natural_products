#script pour générer un diagramme circulaire (pie chart) à partir d'un fichier d'annotation csv

#importation des bibliothèques nécessaires
import csv
import matplotlib.pyplot as plt


#chemin d'accès du fichier d'annotation sans crochets et guillemets
csv_file = r'fichier_dannotation.csv'

#nom de la colonne à analyser (ex: 'pathway_results', 'superclass_results', 'class_results', 'isglycoside','taxonomy')
selected_column = 'pathway_results'

#nom du fichier image en sortie (automatiquement basé sur le nom de colonne)
output_image_name = f"pie_chart_{selected_column}.svg"

#dictionnaire des couleurs personnalisées (à adapter selon les besoins)
category_colors = {
    "Shikimates and Phenylpropanoids": "thistle",
    "Alkaloids": "salmon",
    "Terpenoids": "LightSeaGreen"
}

#couleur par défaut pour les autres catégories non listées ci-dessus
default_color = "gray"

#définiton de la fonction qui lis le fichier CSV et charge les données
def read_csv_file(filename):
    data = []
    with open(filename, 'r', newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            data.append(row)
    return data

#définition de la fonction qui compte les occurences dans la colonne sélectionnée
def map_column_to_categories(data, column_name):
    category_counts = {}
    total_entries = len(data)

    for row in data:
        category_value = row.get(column_name, 'Other')
        if category_value in category_colors:
            category = category_value
        else:
            category = "Other"

        if category not in category_counts:
            category_counts[category] = {
                "count": 0,
                "color": category_colors.get(category, default_color)
            }
        category_counts[category]["count"] += 1

    return category_counts, total_entries

#définition de la fonction qui génère le diagramme camembert (pie chart)
def generate_pie_chart(category_counts, output_file):
    labels = list(category_counts.keys())
    counts = [entry["count"] for entry in category_counts.values()]
    colors = [entry["color"] for entry in category_counts.values()]
    plt.figure(figsize=(10, 6))

    #création du camembert
    plt.pie(counts, colors=colors, startangle=90)
    plt.axis('equal')  # Pour que le camembert soit bien rond

    #sauvegarde et affichage
    plt.savefig(output_file, transparent=True)
    plt.show()

#les étapes du pipeline d'exécution
#lecture du fichier CSV
data = read_csv_file(csv_file)

#comptage des catégories dans la colonne choisie
category_counts, total_entries = map_column_to_categories(data, selected_column)

#génération et sauvegarde du camembert
generate_pie_chart(category_counts, output_image_name)

#affichage dans la console des pourcentages
print("\n📈 Répartition en pourcentages :")
for category, entry in category_counts.items():
    count = entry["count"]
    percentage = (count / total_entries) * 100
    print(f"{category}: {percentage:.1f}%")
