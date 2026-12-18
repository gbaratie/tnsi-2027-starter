"""Page 1 : 🚀 Projet — Vitrine & Présentation Métier.

NOTE ÉTUDIANTS : Cette page est la vitrine interactive de votre groupe.
Vous êtes invités à la personnaliser directement dans ce fichier en Python
(textes, métriques, personas, graphiques, filtres) pour vos démonstrations et soutenances.
"""

import streamlit as st

# En-tête de la vitrine
st.title("🚀 Assistant Métier Intelligent")
st.caption("Mon projet TNSI 2027 — Master 2 MIAGE Apprentissage, Université Paris Dauphine–PSL")

# Bannière d'introduction
st.markdown(
    """
    > 💡 **Vitrine de votre projet de semestre**  
    > Cette page constitue la présentation interactive de votre cas d'usage.  
    > Vous pouvez personnaliser directement ce fichier (`pages/1_projet.py`) avec vos propres textes, métriques et données.
    """
)

# 1. Équipe Projet
st.subheader("👥 Équipe Projet")
team_members = [
    {"nom": "Étudiant 1", "role": "Lead Architecture / Data"},
    {"nom": "Étudiant 2", "role": "Product Owner / Domaine Métier"},
    {"nom": "Étudiant 3", "role": "Ingénieur IA / RAG & Graphes"},
    {"nom": "Étudiant 4", "role": "Développeur Fullstack / Streamlit"},
]

cols_team = st.columns(len(team_members))
for i, member in enumerate(team_members):
    with cols_team[i]:
        st.markdown(
            f"""
            <div style="background-color: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 12px; margin-bottom: 10px;">
                <div style="font-weight: 600; color: #1e293b;">👤 {member['nom']}</div>
                <div style="font-size: 0.85em; color: #64748b;">{member['role']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.divider()

# 2. Problème Métier et Utilisateurs Cibles
col_problem, col_kpi = st.columns([3, 2])

with col_problem:
    st.subheader("🎯 Le Problème Métier")
    st.info(
        "Décrivez ici en quelques lignes la problématique concrète que votre assistant résout pour les utilisateurs. "
        "Exemple (musicothèque de démonstration) : un auditeur ne retrouve plus quel album écouter selon le moment, "
        "car ses notes, critiques et playlists sont dispersées."
    )

    st.subheader("👥 Utilisateurs Cibles & Personas")
    st.markdown(
        """
        - **Auditeur pressé :** Besoin d'une recommandation rapide selon le moment (soir, concentration, trajet).
        - **Curieux :** Besoin de comprendre les liens entre artistes, albums et collaborations.
        """
    )

with col_kpi:
    st.subheader("📊 Valeur & KPIs Attendus")
    st.success("Gains opérationnels visés pour le métier et retour sur investissement.")

    # Exemples d'indicateurs visuels
    m1, m2 = st.columns(2)
    with m1:
        st.metric(label="Gain de temps estimé", value="-40%", delta="Objectif S2-S4")
    with m2:
        st.metric(label="Précision des réponses", value="> 90%", delta="Cible RAG")

st.divider()

# 3. Données & Questions types
col_data, col_questions = st.columns(2)

with col_data:
    st.subheader("📚 Vocabulaire Métier & Données")
    st.markdown("**Termes clés :** `Artiste` `Album` `Morceau` `Style` `Playlist` `Collaboration`")
    
    st.markdown("**Sources de données identifiées :**")
    st.markdown(
        """
        - 📄 Critiques d'albums et fiches d'artistes (Markdown)
        - 🗄️ Bibliothèque musicale structurée (JSON : albums, morceaux, durées)
        - 🌐 Guide d'écoute par moment et glossaire des styles
        """
    )

with col_questions:
    st.subheader("❓ Questions Types des Utilisateurs")
    st.markdown(
        """
        1. **Exacte :** *Quels morceaux « focus » durent moins de cinq minutes ?*
        2. **Sens :** *Quel album d'Amina Sol convient à une écoute nocturne ?*
        3. **Lien :** *Avec quels artistes Amina Sol a-t-elle collaboré ?*
        4. **Hybride :** *Quels morceaux calmes relient Amina Sol et Kaito Vale ?*
        """
    )
