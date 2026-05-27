import streamlit as st
import pandas as pd

# --- CONFIGURATION DE LA PAGE (Mode ultra-léger) ---
st.set_page_config(
    page_title="Révélations",
    page_icon="📜",
    layout="wide"
)

# --- CHARGEMENT ET OPTIMISATION DES DONNÉES ---
@st.cache_data
def load_and_index_data():
    try:
        # Lecture optimisée : on ne charge que les colonnes nécessaires
        columns_to_keep = ['ordre','Vol', 'Num', 'Jour', 'Prophète', 'Ciel', 'Narrateur', 'titre', 'enoncé', 'explication']
        df = pd.read_excel('messages.xlsx', usecols=columns_to_keep)
        
        # Nettoyage de masse en vectoriel (rapide)
        for col in df.columns:
            df[col] = df[col].astype(str).str.strip()
        
        # Création d'une clé unique par message pour une recherche instantanée
        df['index_key'] = "ordre " + df['ordre'] +" - Vol " + df['Vol'] + " - N° " + df['Num']
        
        # On transforme le dataframe en dictionnaire indexé pour un accès direct
        indexed_data = df.set_index('index_key').to_dict(orient='index')
        
        # On garde les listes uniques pour les filtres de la barre latérale
        structure = {
            "volumes": ["Tous"] + sorted(list(df['Vol'].unique())),
            "prophetes": ["Tous"] + list(df['Prophète'].unique()),
            "messages_bruts": df[['index_key', 'Vol', 'Prophète']].to_dict(orient='records'),
            "data": indexed_data
        }
        return structure
    except Exception as e:
        st.error(f"Erreur de lecture du fichier Excel : {e}")
        return None

# Chargement unique en mémoire
db = load_and_index_data()

if not db:
    st.warning("Veuillez vérifier que 'messages.xlsx' est présent et valide.")
    st.stop()

# --- BARRE LATÉRALE (FILTRES ULTRA-RAPIDES) ---
st.sidebar.header("⚡ EXPLORATION")

# Filtres de premier niveau
selected_vol = st.sidebar.selectbox("📖 Volume", db["volumes"])
selected_prophete = st.sidebar.selectbox("👼 Prophète (Ange)", db["prophetes"])

# Filtrage de la liste des titres en mémoire (sans toucher au DataFrame global)
filtrage_rapide = db["messages_bruts"]
if selected_vol != "Tous":
    filtrage_rapide = [m for m in filtrage_rapide if m['Vol'] == selected_vol]
if selected_prophete != "Tous":
    filtrage_rapide = [m for m in filtrage_rapide if m['Prophète'] == selected_prophete]

# Recherche par mot-clé textuel
recherche = st.sidebar.text_input("📝 Mot-clé (Titre)")
if recherche:
    recherche_lower = recherche.lower()
    filtrage_rapide = [m for m in filtrage_rapide if recherche_lower in m['index_key'].lower()]

# Liste des titres disponibles après filtrage
options_disponibles = [m['index_key'] for m in filtrage_rapide]

st.sidebar.markdown("---")

if options_disponibles:
    selected_message_key = st.sidebar.selectbox("📜 Choisir le message", options_disponibles)
    # Accès direct en mémoire O(1) -> instantané
    message = db["data"][selected_message_key]
else:
    st.sidebar.error("Aucun message trouvé.")
    st.stop()


# --- ZONE PRINCIPALE D'AFFICHAGE ---
st.title("🕊️ LES EVANGILES SELON LA PROPHÉTESSE BAGUE WLUNYO")
st.markdown("--sommes-des-evangiles--")

# Métadonnées en ligne (Composants natifs légers)
meta_col1, meta_col2, meta_col3, meta_col4 = st.columns(4)
meta_col1.metric("Reférence", f"N° {message['ordre']} du {message['Vol']}")
meta_col2.metric("Evangile de", f"{message['Prophète']}")
meta_col3.metric("Origine Céleste", message['Ciel'])
meta_col4.metric("Jour recommandé", message['Jour'])

st.markdown("---")

# Titre du message
st.subheader(f"✨ {message['titre']}")
st.caption(f"**Révélé par :** {message['Prophète']} | **Rapporté par :** {message['Narrateur']}")

st.markdown("##")

# Contenu textuel optimisé (Utilisation de conteneurs standards pour éviter le re-calcul graphique)
st.markdown("### 📜 Énoncé / Libellé")
st.info(message['enoncé'])

st.markdown("### 💡 Commentaire de l'Évangéliste")
st.success(message['explication'])

# Pied de page minimaliste
st.markdown("---")
st.caption(f"Propulsé par Streamlit Optimisé • Source : Somme des evangiles  by KDP • Total général : {len(db['data'])} messages.")
