#génération de miror plot

#importation des bibliothèques nécessaires
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

#paramètres utilisateur
file_path = "chemin_daccès_vers_input_for_mirror_plot.csv"
seuil = 0.85
max_intensity = 1000
masses_to_include = [139.0398, 137.0229, 109.0294] #ce sont des exemples
masses_to_exclude_exp = [201.0571, 217.0511, 228.0422]#ce sont des exemples
masses_to_exclude_std = [201.0610, 217.0500, 228.0432]#ce sont des exemples
colors = {'Experimental': 'cadetblue', 'Standard': 'teal'} #ce sont des exemples
legend_names = {
    'Experimental': r'à renseigner',#titre des légendes à renseigner
    'Standard': r'à renseigner'
}
output_file = "mirrorplot.png"

#fonction permettant de compter le nombre de fragments communs entre les spectres expérimental et standard
def count_common_fragments(data):
    experimental_mz = set(data[data['Group'] == 'Experimental']['mz_rounded'])
    standard_mz = set(data[data['Group'] == 'Standard']['mz_rounded'])
    return len(experimental_mz.intersection(standard_mz))

#fonction permettant de charger le fichier d’entrée, de calculer les intensités relatives et de préparer les données pour le mirror plot
def prepare_data(file_path):
    data = pd.read_csv(file_path)
    data['Rel_int'] = data['intensity'] / max_intensity * 100
    data = data[~((data['Group'] == 'Experimental') & (data['Rel_int'] < seuil))]
    exp_specific = pd.read_csv(file_path)
    exp_specific = exp_specific[(exp_specific['Group'] == 'Experimental') & (exp_specific['mz'].isin(masses_to_include))].copy()
    exp_specific['Rel_int'] = exp_specific['intensity'] / max_intensity * 100
    data = pd.concat([data, exp_specific], ignore_index=True)
    for grp in ['Standard', 'Experimental']:
        data.loc[data['Group'] == grp, 'Rel_int'] = np.sqrt(data.loc[data['Group'] == grp, 'Rel_int']) * 10
    data.loc[data['Group'] == 'Standard', 'Rel_int'] *= -1
    data['mz_rounded'] = data['mz'].round(1)
    return data

#fonction permettant de générer le mirror plot, d’identifier les fragments communs et d’annoter les pics sélectionnés
def mirror_plot(data):
    data_grouped = data.groupby('Group')
    top_60_experimental = data[data['Group'] == 'Experimental'].nlargest(60, 'intensity')#sélection des 60 pics les plus intenses : il s'agit d'un exemple, cela peut-être modifié par l'utilisateur
    matching_peaks = top_60_experimental[top_60_experimental['mz_rounded'].isin(
        data[data['Group'] == 'Standard']['mz_rounded'])]
    num_common = count_common_fragments(data)
    print(f"Fragments communs : {num_common}")
    plt.figure(figsize=(10,6))
    for name, group in data_grouped:
        plt.bar(group['mz'], group['Rel_int'], width=0.8, color=colors.get(name,'gray'), label=legend_names.get(name,name))
    for _, row in matching_peaks.iterrows():
        mz_val = row['mz']
        if not any(np.isclose(mz_val, ex, atol=0.001) for ex in masses_to_exclude_exp):
            plt.text(mz_val, row['Rel_int']+3, f"{mz_val:.4f}", ha='center', va='bottom', fontsize=8, color='darkmagenta')
        matched_std = data[(data['Group']=='Standard') & (data['mz_rounded']==row['mz_rounded'])]
        if not matched_std.empty:
            mz_std = matched_std.iloc[0]['mz']
            rel_std = matched_std.iloc[0]['Rel_int']
            if not any(np.isclose(mz_std, ex, atol=0.001) for ex in masses_to_exclude_std):
                plt.text(mz_std, rel_std-3, f"{mz_std:.4f}", ha='center', va='top', fontsize=8, color='darkmagenta')
    for mz_val in masses_to_include:
        row = data[(data['Group']=='Experimental') & (np.isclose(data['mz'], mz_val, atol=0.0005))]
        if not row.empty:
            plt.text(row.iloc[0]['mz'], row.iloc[0]['Rel_int']+3, f"{row.iloc[0]['mz']:.4f}", ha='center', va='bottom', fontsize=8, color='darkmagenta')
    plt.xlabel('m/z', fontsize=12)
    plt.ylabel('Intensité relative (√%)', fontsize=12)
    plt.ylim(-120,120)
    plt.xlim(100,350)
    plt.axhline(0,color='black',linewidth=0.6)
    plt.legend(fontsize='medium')
    plt.grid(False)
    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches='tight', transparent=True)
    plt.show() #la figure apparait directement avec matplotlib et peux être sauvegardée manuellement

#exécution de la fonction principale
if __name__ == "__main__":
    data = prepare_data(file_path)
    mirror_plot(data)
