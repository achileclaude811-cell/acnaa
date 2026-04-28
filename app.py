import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import io
from datetime import datetime

# Configuration de la page
st.set_page_config(page_title="AgriData Analytics | Élevage", layout="wide")

# --- INITIALISATION DES DONNÉES DE DÉMO (12 FICHES) ---
if 'db_elevage' not in st.session_state:
    data_demo = {
        "Date": [datetime.now().strftime("%Y-%m-%d")] * 12,
        "Espèce": ["Bovin", "Caprin", "Volaille", "Bovin", "Porcin", "Bovin", "Volaille", "Caprin", "Porcin", "Bovin", "Volaille", "Caprin"],
        "Poids (kg)": [450, 45, 2.2, 480, 95, 410, 1.9, 52, 98, 465, 2.4, 43],
        "Production_J": [22, 3.5, 0.8, 26, 0, 15, 0.7, 4.2, 0, 21, 0.6, 2.8],
        "Statut_Sante": ["Excellent", "Bon", "Moyen", "Excellent", "Bon", "Critique", "Bon", "Bon", "Excellent", "Bon", "Moyen", "Bon"],
        "Effectif": [1, 5, 120, 1, 15, 1, 150, 4, 18, 1, 90, 8],
        "Cout_Aliment": [1200, 150, 20, 1300, 450, 1400, 18, 180, 400, 1150, 22, 140]
    }
    st.session_state.db_elevage = pd.DataFrame(data_demo)

# --- BARRE LATÉRALE : FORMULAIRE DE COLLECTE ---
with st.sidebar:
    st.header("📥 Collecte de Données")
    with st.form("form_collecte", clear_on_submit=True):
        st.subheader("Identification")
        esp = st.selectbox("Espèce", ["Bovin", "Caprin", "Volaille", "Porcin", "Ovin"])
        race = st.text_input("Race / Souche")
        id_lot = st.text_input("ID Animal ou Lot")
        date_obs = st.date_input("Date du relevé")
        
        st.subheader("Physique & Production")
        poids = st.number_input("Poids moyen (kg)", min_value=0.0)
        prod = st.number_input("Production (Lait/Œufs par jour)", min_value=0.0)
        eff = st.number_input("Effectif total", min_value=1)
        taille = st.number_input("Taille/Gabarit (cm)", min_value=0)
        
        st.subheader("Santé & Suivi")
        sante = st.select_slider("État de santé", options=["Critique", "Moyen", "Bon", "Excellent"])
        vaccin = st.text_input("Dernier vaccin administré")
        mort = st.number_input("Mortalité constatée", min_value=0)
        traitement = st.text_area("Traitements en cours")
        
        st.subheader("Indicateurs Économiques")
        alim_q = st.number_input("Aliment consommé (kg)", min_value=0.0)
        alim_p = st.number_input("Prix unitaire aliment", min_value=0.0)
        eau = st.number_input("Consommation eau (L)", min_value=0.0)
        mo = st.number_input("Main d'œuvre (heures)", min_value=0.0)
        charges = st.number_input("Autres charges", min_value=0.0)
        
        submit = st.form_submit_button("Enregistrer la Fiche")
        
        if submit:
            new_data = {
                "Date": date_obs.strftime("%Y-%m-%d"), "Espèce": esp, "Poids (kg)": poids,
                "Production_J": prod, "Statut_Sante": sante, "Effectif": eff, "Cout_Aliment": alim_q * alim_p
            }
            st.session_state.db_elevage = pd.concat([st.session_state.db_elevage, pd.DataFrame([new_data])], ignore_index=True)
            st.success("Données ajoutées !")

# --- DASHBOARD PRINCIPAL ---
st.title("🚜 AgriData Analytics : Gestion d'Élevage")
df = st.session_state.db_elevage

# 6 KPI Professionnels
k1, k2, k3, k4, k5, k6 = st.columns(6)
k1.metric("Effectif Total", int(df["Effectif"].sum()))
k2.metric("Poids Moyen", f"{df['Poids (kg)'].mean():.1f} kg")
k3.metric("Prod. Totale", f"{df['Production_J'].sum():.1f} u")
k4.metric("Coût Alim. Moyen", f"{df['Cout_Aliment'].mean():.0f} FCFA")
k5.metric("Santé Top (%)", f"{(len(df[df['Statut_Sante']=='Excellent'])/len(df))*100:.0f}%")
k6.metric("Diversité Espèces", df["Espèce"].nunique())

st.markdown("---")

# --- ANALYSE GRAPHIQUE ---
col1, col2 = st.columns(2)
with col1:
    st.subheader("📊 Corrélation Poids vs Production")
    fig1 = px.scatter(df, x="Poids (kg)", y="Production_J", color="Espèce", size="Effectif", template="plotly_white")
    st.plotly_chart(fig1, use_container_width=True)

    st.subheader("📍 Répartition par Santé")
    fig2 = px.pie(df, names="Statut_Sante", hole=0.4, color_discrete_sequence=px.colors.sequential.RdBu)
    st.plotly_chart(fig2, use_container_width=True)

with col2:
    st.subheader("💰 Coûts Alimentaires par Espèce")
    fig3 = px.bar(df, x="Espèce", y="Cout_Aliment", color="Statut_Sante", barmode="group")
    st.plotly_chart(fig3, use_container_width=True)

    st.subheader("🔎 Tableau Croisé : Espèce x Santé")
    st.table(pd.crosstab(df['Espèce'], df['Statut_Sante']))

# --- ANALYSE DESCRIPTIVE ---
st.subheader("📋 Analyse Statistique Descriptive")
stats = df.describe().T
stats['Médiane'] = df.median(numeric_only=True)
stats['Étendue'] = df.max(numeric_only=True) - df.min(numeric_only=True)
st.dataframe(stats[['mean', 'Médiane', 'std', 'min', 'max', 'Étendue']].rename(columns={'mean':'Moyenne', 'std':'Écart-Type'}), use_container_width=True)

# Exportation
csv = df.to_csv(index=False).encode('utf-8')
st.download_button("📥 Exporter les données (CSV)", csv, "rapport_agridata.csv", "text/csv")
