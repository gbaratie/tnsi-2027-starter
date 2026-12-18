"""Page « Et si… ? » : ce qu'une technologie pourrait apporter à votre cas d'usage.

NOTE ÉTUDIANTS : page de réflexion, sans code métier. Complétez la section IoT en S4
et la section blockchain en S6, pendant l'exercice « imaginer » qui suit le cours.
Remplacez les textes entre crochets ; gardez une idée par ligne. Rien n'est à brancher
au reste de l'application : il s'agit d'imaginer, de façon argumentée.
"""

import streamlit as st

# Une entrée par technologie. Chaque champ est une liste de phrases courtes.
IDEAS = {
    "📡 IoT (S4)": {
        "apport": ["[Quel problème de votre cas d'usage des capteurs ou objets connectés résoudraient-ils ?]"],
        "usage": [
            "[Qui l'utiliserait, à quel moment ?]",
            "[Quel objet mesure quoi, et où va la donnée ?]",
        ],
        "donnees": ["[Quelles données nouvelles, à quelle fréquence ?]"],
        "limites": ["[Coût, énergie, sécurité, vie privée : qu'est-ce qui pourrait bloquer ?]"],
    },
    "⛓️ Blockchain (S6)": {
        "apport": ["[Quel besoin de confiance, de traçabilité ou de partage entre acteurs ?]"],
        "usage": [
            "[Quels acteurs écrivent dans le registre, lesquels le lisent ?]",
            "[Quelle opération serait enregistrée ?]",
        ],
        "donnees": ["[Que met-on dans le registre, et que garde-t-on hors chaîne ?]"],
        "limites": ["[Une base de données partagée suffirait-elle ? Pourquoi ?]"],
    },
}

SECTIONS = (
    ("apport", "Ce que la technologie apporterait"),
    ("usage", "Comment elle serait utilisée"),
    ("donnees", "Les données concernées"),
    ("limites", "Limites et alternatives"),
)

st.title("🔭 Et si… ?")
st.caption("Imaginer ce que l'IoT et la blockchain pourraient apporter à notre cas d'usage. Exercice de réflexion : rien n'est intégré au projet.")

for technology, idea in IDEAS.items():
    st.header(technology)
    columns = st.columns(2)
    for index, (key, title) in enumerate(SECTIONS):
        with columns[index % 2]:
            st.subheader(title)
            for line in idea[key]:
                st.markdown(f"- {line}")
    st.divider()
