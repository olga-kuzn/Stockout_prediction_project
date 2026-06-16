import streamlit as st

st.set_page_config(
    page_title="Progetto di previsione Out-of-Stock",
    layout="wide"
)

st.title("Progetto di previsione Out-of-Stock")

st.subheader("Obiettivo del progetto")

st.write("""
Questo progetto analizza il fenomeno degli stockout nel retail fresco e sviluppa
una dashboard interattiva per monitorare i principali KPI, individuare pattern
critici e stimare il rischio di stockout nel giorno successivo.
""")

st.subheader("Dataset")

st.write("""
Il progetto utilizza il dataset pubblico **FreshRetailNet-50K** di Dingdong-Inc,
pubblicato su Hugging Face. Il dataset riguarda il retail fresco in Cina ed è
pensato per analisi di domanda, disponibilità a scaffale e stockout.
""")

st.markdown("""
**Dimensione del dataset originale**
- Circa **4,85 milioni di righe**
- Split: **4,5 milioni train** e **350 mila eval**
- Formato tabellare/parquet
- Dati relativi a store, prodotti freschi, vendite, stock status, promozioni,
  festività e meteo
""")

st.markdown("**Gruppi di variabili principali**")

with st.container(border=True):

    row1 = st.columns(3)

    with row1[0]:
        st.markdown("""
        **Store e organizzazione**
        - città
        - store
        - gruppo manageriale
        """)

    with row1[1]:
        st.markdown("""
        **Prodotto**
        - categoria 1
        - categoria 2
        - categoria 3
        - prodotto/SKU
        """)

    with row1[2]:
        st.markdown("""
        **Tempo**
        - data
        - giorno della settimana
        - mese
        - weekend
        """)

    row2 = st.columns(3)

    with row2[0]:
        st.markdown("""
        **Vendite e disponibilità**
        - vendite giornaliere
        - ore di vendita
        - stock status orario
        - ore di stockout
        """)

    with row2[1]:
        st.markdown("""
        **Promozioni e calendario**
        - prezzo dopo sconto
        - promozione
        - festività
        """)

    with row2[2]:
        st.markdown("""
        **Meteo**
        - precipitazioni
        - temperatura media
        - umidità media
        - vento medio
        """)

st.subheader("Cosa misuriamo")

st.markdown("""
- **OOS rate**: percentuale di casi in cui si verifica uno stockout.
- **Ore medie OOS**: durata media dello stockout quando presente.
- **Probabilità OOS domani**: output del modello di machine learning.
""")

st.subheader("Perché è importante")

st.write("""
Nel retail fresco, uno stockout può generare vendite perse, peggioramento
dell’esperienza cliente e difficoltà nella gestione operativa.  
Una dashboard predittiva può supportare decisioni più rapide su riordino,
promozioni e priorità di controllo.
""")

st.image(
    "data/meme_ice_cream.png",
    width=500,
    caption="Quando il cliente cerca il suo prodotto preferito e trova uno stockout..."
)

st.subheader("Struttura dell'app")

st.markdown("""
Usa il menu laterale per navigare tra:

1. **Dashboard KPI**: analisi descrittiva degli stockout.
2. **Previsione OOS**: simulazione del rischio di stockout per il giorno successivo.
""")