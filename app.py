# environnement : env_beans
# streamlit     : 1.55.0  (derniere version disponible)
# pandas        : 2.3.3   (pip install pandas)
# matplotlib    : 3.10.8  (pip install matplotlib)
# seaborn       : 0.13.2  (pip install seaborn)
# numpy         : 2.4.3   (pip install numpy)
# pyarrow       : 14.0.2  (pip install pyarrow==14.0.2 - version fixee, 23+ incompatible avec streamlit 1.55)
#
# lancer l'app : & ".\env_beans\Scripts\streamlit.exe" run app.py

import streamlit as st
import numpy as np
from matplotlib import pyplot as plt
from pandas import read_csv
import pandas as pd
import seaborn as sns
from pandas.plotting import scatter_matrix

st.sidebar.title("Beans and Pods :")
menu=st.sidebar.selectbox("Navigation",['Les données','Peek at the data','Statistiques','Corrélation','Visualisation','Rapport'])

st.markdown(
        """
        <div style='text-align:center'>
        <h1> Beans and Pods </h1>

        <p style='color:blue'> Analyse des données de ventes </p>

        </div>

        """,unsafe_allow_html=True
    )


chemin='BeansDataSet.csv'
col=['Channel','Region','Robusta','Arabica','Espresso','Lungo','Latte','Cappuccino']
ligne=[f'Transaction_{x}' for x in range(1,441)]
data=read_csv(chemin,names=col,skiprows=1)
data=data.dropna()
data=data.reset_index(drop=True)
data.index=ligne

PRODUITS=['Robusta','Arabica','Espresso','Lungo','Latte','Cappuccino']

if menu=='Les données':
    st.header('Affichage des données')
    st.dataframe(data)

elif menu=='Peek at the data':
    st.header('Peek at the data:')
    st.subheader('Les dimensions : ')
    st.write('Le nombre de transactions :',data.shape[0])
    st.write('Le nombre de descripteurs :',data.shape[1])

    st.subheader('les 5 premieres lignes : ')
    st.dataframe(data.head())
    st.subheader('les 5 dernières lignes : ')
    st.dataframe(data.tail())
    st.header('Les types des données :')
    st.write(data.dtypes)

    st.header('Distribution du Channel')
    count_channel=data.groupby('Channel').size()
    st.write(count_channel)
    figure,ax=plt.subplots()
    data['Channel'].value_counts().plot(kind='bar',color=['#6F4E37','#C8A882'],ax=ax)
    ax.set_xlabel('Canal : Store ou Online')
    ax.set_ylabel('Nombre de transactions')
    st.pyplot(figure)

    figure,ax=plt.subplots()
    data['Channel'].value_counts().plot(kind='pie',colors=['#6F4E37','#C8A882'],ax=ax)
    ax.set_xlabel('Canal : Store ou Online')
    ax.set_ylabel('Nombre de transactions')
    st.pyplot(figure)

    st.header('Distribution de la Region')
    count_region=data.groupby('Region').size()
    st.write(count_region)
    figure,ax=plt.subplots()
    data['Region'].value_counts().plot(kind='bar',color=['#8B4513','#D2691E','#F4A460'],ax=ax)
    ax.set_xlabel('Region')
    ax.set_ylabel('Nombre de transactions')
    st.pyplot(figure)

elif menu=='Statistiques':
    st.header('Statistiques descriptives')
    st.write(data.describe())

    st.header('La Moyenne :')
    st.write(data.mean(numeric_only=True))

    st.header('La Mediane :')
    st.write(data.median(numeric_only=True))

    st.header('La Variance :')
    st.write(data.var(numeric_only=True))

    st.header("L'Ecart-Type :")
    st.write(data.std(numeric_only=True))

    st.header("L'Etendue (max - min) :")
    df=data.select_dtypes(include="number")
    st.write(df.max()-df.min())

    st.header('Les Quartiles (Q1, Q2, Q3) :')
    quartiles=[]
    for produit in df.columns:
        Q1=np.percentile(df[produit],25)
        Q2=np.percentile(df[produit],50)
        Q3=np.percentile(df[produit],75)
        quartiles.append({
            'Produit':produit,
            'Q1 (25%)':round(Q1,2),
            'Q2 - Mediane (50%)':round(Q2,2),
            'Q3 (75%)':round(Q3,2)
        })
    st.write(pd.DataFrame(quartiles))

    st.header('Statistiques par Canal et Region :')
    col1,col2=st.columns(2)
    with col1:
        channel_choisi=st.selectbox('Filtrer par Canal :',['Tous','Online','Store'])
    with col2:
        region_choisie=st.selectbox('Filtrer par Region :',['Toutes','North','South','Central'])
    data_filtre=data.copy()
    if channel_choisi!='Tous':
        data_filtre=data_filtre[data_filtre['Channel']==channel_choisi]
    if region_choisie!='Toutes':
        data_filtre=data_filtre[data_filtre['Region']==region_choisie]
    st.write('Transactions affichees :',data_filtre.shape[0])
    st.write(data_filtre.describe())

elif menu=='Corrélation':
    st.header('La corrélation de Pearson')
    figure,ax=plt.subplots(figsize=(15,15))
    sns.heatmap(data.corr(method='pearson',numeric_only=True),annot=True,fmt='.2f',cmap='coolwarm',ax=ax)
    st.pyplot(figure)

    st.header('La corrélation de Spearman')
    figure,ax=plt.subplots(figsize=(15,15))
    sns.heatmap(data.corr(method='spearman',numeric_only=True),annot=True,fmt='.2f',cmap='coolwarm',ax=ax)
    st.pyplot(figure)

    st.header('Interpretation des correlations :')
    st.markdown("""
    | Valeur de r | Force de la corrélation |
    |---|---|
    | 0.0 < 0.1 | Aucune corrélation |
    | 0.1 < 0.3 | Faible corrélation |
    | 0.3 < 0.5 | Corrélation moyenne |
    | 0.5 < 0.7 | Corrélation élevée |
    | 0.7 < 1.0 | Corrélation très élevée |
    """)

    st.header('Correlations remarquables :')
    corr_matrix=data.corr(method='pearson',numeric_only=True).round(2)
    paires=[]
    produits=corr_matrix.columns.tolist()
    for i in range(len(produits)):
        for j in range(i+1,len(produits)):
            r=corr_matrix.iloc[i,j]
            paires.append({
                'Produit 1':produits[i],
                'Produit 2':produits[j],
                'r (Pearson)':r,
                'Force':(
                    'Tres elevee' if abs(r)>=0.7 else
                    'Elevee'      if abs(r)>=0.5 else
                    'Moyenne'     if abs(r)>=0.3 else
                    'Faible'      if abs(r)>=0.1 else
                    'Aucune'
                ),
                'Direction':'Positive' if r>0 else 'Negative'
            })
    paires_df=pd.DataFrame(paires)
    paires_df=paires_df.reindex(paires_df['r (Pearson)'].abs().sort_values(ascending=False).index)
    st.write(paires_df)

    st.header('Scatter plots :')
    col1,col2=st.columns(2)
    with col1:
        st.subheader('Espresso vs Latte (r = 0.92)')
        figure,ax=plt.subplots()
        ax.scatter(data['Espresso'],data['Latte'],color='#6F4E37',alpha=0.5)
        ax.set_xlabel('Espresso')
        ax.set_ylabel('Latte')
        st.pyplot(figure)
    with col2:
        st.subheader('Arabica vs Espresso (r = 0.73)')
        figure,ax=plt.subplots()
        ax.scatter(data['Arabica'],data['Espresso'],color='#C8A882',alpha=0.5)
        ax.set_xlabel('Arabica')
        ax.set_ylabel('Espresso')
        st.pyplot(figure)

elif menu=='Visualisation':
    st.header('Techniques de visualisations :')

    st.subheader('Histogramme des variables :')
    data[PRODUITS].hist(bins=20,figsize=(15,10),grid=True,layout=(2,3))
    st.pyplot(plt.gcf())

    st.subheader('Graphes de densités :')
    figure,axes=plt.subplots(2,3,figsize=(15,10))
    axes=axes.flatten()
    for i,produit in enumerate(PRODUITS):
        sns.kdeplot(data[produit],ax=axes[i],fill=True,color='#6F4E37')
        axes[i].set_title(produit)
        axes[i].set_xlabel('')
    plt.tight_layout()
    st.pyplot(figure)

    st.subheader('Scatter Matrices :')
    scatter_matrix(data[PRODUITS],figsize=(15,15),c='g',alpha=0.5)
    st.pyplot(plt.gcf())

    st.subheader('Les Pairplots par Canal :')
    data_plot=data[['Channel','Robusta','Espresso','Latte']].copy()
    sns.pairplot(data_plot,hue='Channel',palette={'Online':'#6F4E37','Store':'#C8A882'})
    st.pyplot(plt.gcf())

    st.subheader('Les Pairplots par Region :')
    data_plot2=data[['Region','Robusta','Espresso','Latte']].copy()
    sns.pairplot(data_plot2,hue='Region',palette={'North':'#8B4513','South':'#D2691E','Central':'#F4A460'})
    st.pyplot(plt.gcf())

    # Les Boites à Moustaches
    st.subheader('Les Boites à Moustaches :')
    data[PRODUITS].plot(kind='box',layout=(2,3),figsize=(15,10),subplots=True,sharex=False,sharey=False)
    st.pyplot(plt.gcf())

    st.subheader('Ventes totales par produit :')
    ventes_totales=data[PRODUITS].sum().sort_values(ascending=False)
    figure,ax=plt.subplots(figsize=(10,5))
    ventes_totales.plot(kind='bar',color=['#6F4E37','#8B4513','#D2691E','#C8A882','#F4A460','#DEB887'],ax=ax,edgecolor='black')
    ax.set_title('Ventes totales par produit')
    ax.set_xlabel('Produit')
    ax.set_ylabel('Ventes totales')
    ax.tick_params(axis='x',rotation=0)
    st.pyplot(figure)

    st.subheader('Ventes moyennes par Canal :')
    ventes_channel=data.groupby('Channel')[PRODUITS].mean().round(0)
    st.write(ventes_channel)
    figure,ax=plt.subplots(figsize=(12,5))
    ventes_channel.T.plot(kind='bar',color=['#6F4E37','#C8A882'],ax=ax,edgecolor='black')
    ax.set_title('Ventes moyennes par Canal')
    ax.set_xlabel('Produit')
    ax.set_ylabel('Ventes moyennes')
    ax.tick_params(axis='x',rotation=0)
    ax.legend(title='Canal')
    st.pyplot(figure)

    st.subheader('Ventes moyennes par Region :')
    ventes_region=data.groupby('Region')[PRODUITS].mean().round(0)
    st.write(ventes_region)
    figure,ax=plt.subplots(figsize=(12,5))
    ventes_region.T.plot(kind='bar',color=['#8B4513','#D2691E','#F4A460'],ax=ax,edgecolor='black')
    ax.set_title('Ventes moyennes par Region')
    ax.set_xlabel('Produit')
    ax.set_ylabel('Ventes moyennes')
    ax.tick_params(axis='x',rotation=0)
    ax.legend(title='Region')
    st.pyplot(figure)

    df=data.select_dtypes(include="number")
    resultat=[]

    for col in df.columns:

        Q1=np.percentile(df[col],25)
        Q2=np.percentile(df[col],50) # La médiane
        Q3=np.percentile(df[col],75)

        # Calcul du nombres de valeurs aberrantes (outliers)

        IQR=Q3-Q1
        born_inf=Q1-1.5*IQR
        born_sup=Q3+1.5*IQR
        nb_out_inf=np.sum(df[col]<born_inf)
        nb_out_sup=np.sum(df[col]>born_sup)
        nb_total=nb_out_inf+nb_out_sup

        resultat.append({
            "Col":col,
            "Q1":Q1,
            "Q2":Q2,
            "Q3":Q3,
            "Born_inf":born_inf,
            "Born_sup":born_sup,
            "nb_out_inf":nb_out_inf,
            "nb_out_sup":nb_out_sup,
            "Total":nb_total
        })

    resultat_df=pd.DataFrame(resultat).sort_values("Total",ascending=True)
    st.dataframe(resultat_df)

else:
    st.header("Rapport d'analyse :")

    st.subheader('Résumé pour les propriétaires de Beans and Pods')
    st.write('Nous avons analysé 440 transactions de vente réparties dans 3 régions (South, North, Central) et 2 canaux (magasins et en ligne).')

    st.subheader('Où Beans and Pods gagne le plus d\'argent :')
    ventes_totales=data[PRODUITS].sum().sort_values(ascending=False)
    total_general=ventes_totales.sum()
    parts=[]
    for produit in ventes_totales.index:
        parts.append({
            'Produit':produit,
            'Ventes totales':round(float(ventes_totales[produit]),0),
            'Part des ventes (%)':round(float(ventes_totales[produit])/total_general*100,1)
        })
    st.write(pd.DataFrame(parts))

    figure,ax=plt.subplots(figsize=(8,6))
    colors=['#6F4E37','#8B4513','#D2691E','#C8A882','#F4A460','#DEB887']
    ventes_totales.plot(kind='pie',colors=colors,ax=ax,autopct='%1.1f%%',startangle=90)
    ax.set_title('Répartition des ventes par produit')
    ax.set_ylabel('')
    st.pyplot(figure)

    st.write('Conclusion : Le Robusta représente 36% des ventes et l\'Espresso 24%. Ces deux produits génèrent 60% des revenus de Beans and Pods.')

    st.subheader('Online vs Magasin : qui vend quoi ?')
    ventes_channel=data.groupby('Channel')[PRODUITS].mean().round(0)
    st.write(ventes_channel)

    figure,ax=plt.subplots(figsize=(12,5))
    ventes_channel.T.plot(kind='bar',color=['#6F4E37','#C8A882'],ax=ax,edgecolor='black')
    ax.set_title('Ventes moyennes par transaction - Online vs Store')
    ax.set_xlabel('Produit')
    ax.set_ylabel('Ventes moyennes')
    ax.tick_params(axis='x',rotation=0)
    ax.legend(title='Canal')
    st.pyplot(figure)

    st.write('Canal Online : fort en Espresso (16 323 en moyenne), Latte (7 270) et Arabica (10 716). Clientele : entreprises et bureaux.')
    st.write('Canal Store : fort en Robusta (13 476 en moyenne) et Lungo (3 748). Clientele : particuliers et familles.')

    st.subheader('Quelle région génère le plus de revenus ?')
    ventes_region_total=data.groupby('Region')[PRODUITS].sum()
    ventes_region_total['TOTAL']=ventes_region_total.sum(axis=1)
    ventes_region_total=ventes_region_total.sort_values('TOTAL',ascending=False)
    st.write(ventes_region_total)

    figure,ax=plt.subplots(figsize=(8,5))
    ventes_region_total['TOTAL'].plot(kind='bar',color=['#6F4E37','#D2691E','#F4A460'],ax=ax,edgecolor='black')
    ax.set_title('Ventes totales par Region')
    ax.set_xlabel('Region')
    ax.set_ylabel('Ventes totales')
    ax.tick_params(axis='x',rotation=0)
    st.pyplot(figure)

    st.write('Conclusion : La region South génère 73% des revenus totaux. C\'est de loin la région la plus importante pour Beans and Pods.')

    st.subheader('Recommandations pour la campagne marketing :')
    st.write('1 - Investir dans le Robusta et l\'Espresso : ces deux produits représentent 60% des revenus. Créer des offres groupées Robusta + Espresso pour augmenter le panier moyen.')
    st.write('2 - Cibler la region South en priorité : elle génère 73% des revenus. Concentrer le budget marketing ici pour maximiser le retour sur investissement.')
    st.write('3 - Développer le canal Online pour les gousses : les clients Online achètent 4 fois plus d\'Espresso et 9 fois plus de Latte. Créer des abonnements mensuels pour les bureaux et entreprises.')
    st.write('4 - Ventes croisées Espresso + Latte : corrélation de 0.92. Proposer des offres combinées avec une réduction de 10%.')
    st.write('5 - Relancer les regions North et Central : elles représentent seulement 27% des revenus. Une campagne locale ciblée pourrait augmenter les revenus globaux.')

    st.subheader('Données supplémentaires à collecter :')
    donnees_supp=[
        {'Donnée à collecter':'Date de la transaction','Pourquoi ?':'Identifier les saisons de forte vente'},
        {'Donnée à collecter':'Prix unitaire de chaque produit','Pourquoi ?':'Calculer les revenus réels et la rentabilité'},
        {'Donnée à collecter':'Identifiant client (ID)','Pourquoi ?':'Mesurer la fidélisation et les clients réguliers'},
        {'Donnée à collecter':'Age et profil du client','Pourquoi ?':'Adapter la campagne selon les segments'},
        {'Donnée à collecter':'Moyen de paiement','Pourquoi ?':'Comprendre les preferences Online vs Store'},
        {'Donnée à collecter':'Cout d\'acquisition (publicite)','Pourquoi ?':'Mesurer le retour sur investissement marketing'},
        {'Donnée à collecter':'Evaluations clients (satisfaction)','Pourquoi ?':'Identifier les produits a ameliorer'},
    ]
    st.write(pd.DataFrame(donnees_supp))

    st.subheader('Tableau synthèse :')
    synthese=[
        {'Indicateur':'Produit N1','Résultat':'Robusta - 36.1% des ventes totales'},
        {'Indicateur':'Produit N2','Résultat':'Espresso - 23.9% des ventes totales'},
        {'Indicateur':'Region la plus forte','Résultat':'South - 73% des revenus totaux'},
        {'Indicateur':'Canal Online','Résultat':'Espresso + Latte (bureaux/entreprises)'},
        {'Indicateur':'Canal Store','Résultat':'Robusta + Lungo (particuliers)'},
        {'Indicateur':'Corrélation la plus forte','Résultat':'Espresso - Latte (r = 0.92)'},
        {'Indicateur':'Opportunite principale','Résultat':'Développer Online + cibler North/Central'},
    ]
    st.write(pd.DataFrame(synthese))

# lien GitHub - dans la sidebar
st.sidebar.markdown('---')
st.sidebar.write('lien git hub :')
st.sidebar.write('https://github.com/badabra/beans-and-pods')
# lien GitHub - à la fin de chaque page
st.markdown('---')
st.write('lien git hub :')
st.write('https://github.com/badabra/beans-and-pods')