import streamlit as st
import pandas as pd
import joblib

st.title("Previsione rischio stockout")

@st.cache_resource
def load_model():
    return joblib.load("models/oos_rf_pipeline.pkl")

model = load_model()

@st.cache_data
def load_data():
    return pd.read_csv("data/freshretail_city3.csv")

df = load_data()

#st.write(df.columns.tolist())

#Mapping

giorni_map = {
    "Lunedì": 0,
    "Martedì": 1,
    "Mercoledì": 2,
    "Giovedì": 3,
    "Venerdì": 4,
    "Sabato": 5,
    "Domenica": 6
}

mesi_map = {
    "Gennaio": 1,
    "Febbraio": 2,
    "Marzo": 3,
    "Aprile": 4,
    "Maggio": 5,
    "Giugno": 6,
    "Luglio": 7,
    "Agosto": 8,
    "Settembre": 9,
    "Ottobre": 10,
    "Novembre": 11,
    "Dicembre": 12
}
manager_map = {
    0: "Manager Nord",
    1: "Manager Centro",
    2: "Manager Sud",
    3: "Manager Est",
    4: "Manager Ovest",
    5: "Manager Premium",
    6: "Manager Fresh"
}
categoria_1_map = {
    1: "Altro fresco",
    4: "Frutta fresca",
    5: "Verdura fresca",
    6: "Erbe aromatiche",
    7: "Insalate e mix pronti",
    8: "Funghi e germogli",
    10: "Latticini",
    11: "Uova",
    14: "Burro e panna",
    15: "Formaggi",
    16: "Carne fresca",
    17: "Carni speciali",
    18: "Pesce e seafood",
    19: "Prodotti ittici premium",
    20: "Piatti pronti",
    21: "Prodotti da forno",
    22: "Pasta fresca",
    24: "Tofu e alternative vegetali",
    25: "Salse e condimenti freschi",
    26: "Dessert freschi",
    27: "Bevande fresche",
    28: "Surgelati",
    29: "Snack freschi",
    30: "Prodotti stagionali",
    31: "Dispensa fresca"
}
df["manager_nome"] = df["management_group_id"].map(manager_map)


df["categoria_1_nome"] = df["first_category_id"].map(categoria_1_map)

df["categoria_2_nome"] = (
    df["categoria_1_nome"]
    + " - Linea "
    + df["second_category_id"].astype(str)
)

df["categoria_3_nome"] = (
    "Famiglia prodotto "
    + df["third_category_id"].astype(str)
)

df["prodotto_nome"] = (
    "SKU "
    + df["product_id"].astype(str)
)

store_map = {
    store: f"Store {store}"
    for store in sorted(df["store_id"].unique())
}

df["negozio_nome"] = df["store_id"].map(store_map)

#Input

st.write("Inserisci i dati per stimare la probabilità di stockout domani.")

vendite = st.slider("Vendite", 0.0, 10.0, 0.6)
prezzo_perc_dopo_sconto = st.slider(
    "Prezzo dopo sconto",
    float(df["discount"].min()),
    float(df["discount"].max()),
    float(df["discount"].median())
)
promozione = 1 if st.pills("Promozione", ["No", "Sì"], default="No") == "Sì" else 0

mese_label = st.selectbox("Mese", list(mesi_map.keys()))
mese = mesi_map[mese_label]
giorno_label = st.selectbox("Giorno settimana", list(giorni_map.keys()))
giorno_settimana = giorni_map[giorno_label]
weekend = 1 if giorno_settimana in [5, 6] else 0
festivo = 1 if st.pills("Festivo", ["No", "Sì"], default="No") == "Sì" else 0

temp_media = st.slider("Temperatura media", -10.0, 40.0, 20.0)
precipitazioni = st.slider("Precipitazioni", 0.0, 100.0, 0.0)
umidita_media = st.slider("Umidità media", 0.0, 100.0, 60.0)
vento_medio = st.slider("Vento medio", 0.0, 20.0, 2.0)

negozio_nome = st.selectbox(
    "Negozio",
    sorted(df["negozio_nome"].dropna().unique())
)
manager_nome = st.selectbox(
    "Manager",
    sorted(df["manager_nome"].dropna().unique())
)
#Gerarchia categorie nella selezione

categoria_1_nome = st.selectbox(
    "Categoria",
    sorted(df["categoria_1_nome"].dropna().unique())
)

df_cat1 = df[df["categoria_1_nome"] == categoria_1_nome]

categoria_2_nome = st.selectbox(
    "Sottocategoria",
    sorted(df_cat1["categoria_2_nome"].dropna().unique())
)

df_cat2 = df_cat1[df_cat1["categoria_2_nome"] == categoria_2_nome]

categoria_3_nome = st.selectbox(
    "Famiglia prodotto",
    sorted(df_cat2["categoria_3_nome"].dropna().unique())
)

df_cat3 = df_cat2[df_cat2["categoria_3_nome"] == categoria_3_nome]

prodotto_nome = st.selectbox(
    "Prodotto",
    sorted(df_cat3["prodotto_nome"].dropna().unique())
)

#Input DF per il modello

input_df = pd.DataFrame([{
    "vendite": vendite,
    "prezzo_perc_dopo_sconto": prezzo_perc_dopo_sconto,
    "festivo": festivo,
    "promozione": promozione,
    "precipitazioni": precipitazioni,
    "temp_media": temp_media,
    "umidita_media": umidita_media,
    "vento_medio": vento_medio,
    "giorno_settimana": giorno_settimana,
    "mese": mese,
    "weekend": weekend,
    "categoria_1_nome": categoria_1_nome,
    "manager_nome": manager_nome,
    "categoria_2_nome": categoria_2_nome,
    "categoria_3_nome": categoria_3_nome,
    "prodotto_nome": prodotto_nome,
    "negozio_nome": negozio_nome
}])

st.dataframe(input_df)

if st.button("Calcola previsione"):
    prob_oos = model.predict_proba(input_df)[:, 1][0]
    pred = model.predict(input_df)[0]

    st.metric("Probabilità OOS domani", f"{prob_oos:.1%}")

    if pred == 1:
        st.warning("Rischio stockout previsto")
    else:
        st.success("Stockout non previsto")