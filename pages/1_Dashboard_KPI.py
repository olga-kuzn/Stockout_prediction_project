import streamlit as st
import pandas as pd
import plotly.express as px
from plotly.subplots import make_subplots
import plotly.graph_objects as go

#st.set_page_config(layout="wide")

@st.cache_data
def load_data():
    df = pd.read_csv("data/freshretail_dashboard_mapped.csv")
    df["data"] = pd.to_datetime(df["data"])
    return df

df = load_data()



OOS_MIN = (
    df.groupby("citta_nome")["ore_oos"]
    .apply(lambda x: (x > 0).mean())
    .min()
)

OOS_MAX = (
    df.groupby("citta_nome")["ore_oos"]
    .apply(lambda x: (x > 0).mean())
    .max()
)

# Limiti fissi
OOS_ORE_MIN = (
    df.loc[df["ore_oos"] > 0, "ore_oos"]
    .min()
)

OOS_ORE_MAX = (
    df.loc[df["ore_oos"] > 0, "ore_oos"]
    .max()
)

top10_categorie = (
    df
    .groupby("categoria_1_nome")["vendite"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
    .index
    .tolist()
)

st.title("Fresh Retail Stockout Dashboard")

# FILTRI

#st.sidebar.subheader("Città")

citta_options = sorted(df["citta_nome"].unique())

citta = st.sidebar.pills(
    "Citta",
    options=sorted(df["citta_nome"].unique()),
    default=sorted(df["citta_nome"].unique()),
    selection_mode="multi"
)

sconto = st.sidebar.pills(
    "Sconto",
    options=["Tutti", "Sì", "No"],
    default="Tutti"
)

promozione = st.sidebar.pills(
    "Promozione",
    options=["Tutti", "Sì", "No"],
    default="Tutti"
)

festivo = st.sidebar.pills(
    "Festivo",
    options=["Tutti", "Sì", "No"],
    default="Tutti"
)

temp_range = st.sidebar.slider(
    "Temperatura media (°C)",
    float(df["temp_media"].min()),
    float(df["temp_media"].max()),
    (
        float(df["temp_media"].min()),
        float(df["temp_media"].max())
    )
)

# categoria_trend = st.sidebar.selectbox(
#     "Categoria per trend",
#     options=["Tutte"] + sorted(df["categoria_1_nome"].unique())
# )

# APPLICO FILTRI

df_filtrato = df[df["citta_nome"].isin(citta)]

# Sconto
if sconto == "Sì":
    df_filtrato = df_filtrato[
        df_filtrato["sconto_presente"] == 1
    ]

if sconto == "No":
    df_filtrato = df_filtrato[
        df_filtrato["sconto_presente"] == 0
    ]

# Promozione
if promozione == "Sì":
    df_filtrato = df_filtrato[
        df_filtrato["promozione"] == 1
    ]

if promozione == "No":
    df_filtrato = df_filtrato[
        df_filtrato["promozione"] == 0
    ]

# Festivo
if festivo == "Sì":
    df_filtrato = df_filtrato[
        df_filtrato["festivo"] == 1
    ]

if festivo == "No":
    df_filtrato = df_filtrato[
        df_filtrato["festivo"] == 0
    ]

# Temperatura
df_filtrato = df_filtrato[
    (df_filtrato["temp_media"] >= temp_range[0])
    &
    (df_filtrato["temp_media"] <= temp_range[1])
]

# df_trend = df_filtrato.copy()

# if categoria_trend != "Tutte":
#     df_trend = df_trend[
#         df_trend["categoria_1_nome"] == categoria_trend
#     ]

# ==========================
# KPI
# ==========================

st.subheader("KPI principali")

oos_rate = (df_filtrato["ore_oos"] > 0).mean()

ore_oos_medie = df_filtrato.loc[
    df_filtrato["ore_oos"] > 0,
    "ore_oos"
].mean()

vendite_totali = df_filtrato["vendite"].sum()
prodotti_unici = df_filtrato["prodotto"].nunique()

col1, col2, col3, col4 = st.columns(4)

col1.metric("OOS rate", f"{oos_rate:.1%}")
col2.metric("Ore medie OOS se presente", f"{ore_oos_medie:.2f}")
col3.metric("Vendite totali", f"{vendite_totali:,.0f}")
col4.metric("Prodotti unici", prodotti_unici)

st.caption(f"Righe filtrate: {len(df_filtrato):,}")

# GRAFICO 1

mappa_df = (
    df_filtrato
    .groupby("citta_nome", as_index=False)
    .agg(
        oos_rate=("ore_oos", lambda x: (x > 0).mean()),
        ore_oos_medie=("ore_oos", lambda x: x[x > 0].mean())
    )
)

# Normalizzazione dimensione cerchi
# Normalizzazione dimensione cerchi
MIN_SIZE = 10
MAX_SIZE = 55

ore_min = mappa_df["ore_oos_medie"].min()
ore_max = mappa_df["ore_oos_medie"].max()

if ore_max == ore_min:
    mappa_df["marker_size"] = (MIN_SIZE + MAX_SIZE) / 2
else:
    mappa_df["marker_size"] = (
        MIN_SIZE
        + (mappa_df["ore_oos_medie"] - ore_min)
        / (ore_max - ore_min)
        * (MAX_SIZE - MIN_SIZE)
    )

coordinate = {
    "Shanghai": {"lat": 31.23, "lon": 121.47},
    "Shenzhen": {"lat": 22.54, "lon": 114.06},
    "Chengdu": {"lat": 30.57, "lon": 104.06},
    "Beijing": {"lat": 39.90, "lon": 116.40},
    "Harbin": {"lat": 45.80, "lon": 126.53}
}

mappa_df["lat"] = mappa_df["citta_nome"].map(
    lambda x: coordinate[x]["lat"]
)

mappa_df["lon"] = mappa_df["citta_nome"].map(
    lambda x: coordinate[x]["lon"]
)

# Grafico stesso

st.subheader("Stockout per città")

fig = px.scatter_map(
    mappa_df,
    lat="lat",
    lon="lon",
    color="oos_rate",
    range_color=[OOS_MIN, OOS_MAX],
    size="marker_size",
    text="citta_nome",
    hover_name="citta_nome",
    hover_data={
        "oos_rate": ":.1%",
        "ore_oos_medie": ":.2f",
        "marker_size": False,
        "lat": False,
        "lon": False
    },
    zoom=3,
    height=600,
    size_max=40,
    color_continuous_scale="YlOrRd"
)

fig.update_traces(
    textposition="bottom center",
    textfont=dict(
        color="black",
        size=12
    )
)

fig.update_layout(
    margin=dict(
        l=0,
        r=0,
        t=30,
        b=0
    )
)

st.plotly_chart(
    fig,
    use_container_width=True
)
st.caption(
    "Colore = frequenza degli stockout (% OOS). "
    "Dimensione = durata media dello stockout quando presente."
)
#st.dataframe(mappa_df)

# GRAFICO 2

st.subheader("Stockout per categoria prodotto")

categorie_df = (
    df_filtrato
    .groupby("categoria_1_nome", as_index=False)
    .agg(
        oos_rate=("ore_oos", lambda x: (x > 0).mean()),
        ore_oos_medie=("ore_oos", lambda x: x[x > 0].mean())
    )
    .sort_values("oos_rate", ascending=True)
)

# Mantieni solo la Top 10

categorie_df = categorie_df[
    categorie_df["categoria_1_nome"].isin(top10_categorie)
]

ordine_categorie = (
    df
    .groupby("categoria_1_nome")["ore_oos"]
    .apply(lambda x: (x > 0).mean())
    .sort_values(ascending=False)
    .index
    .tolist()
)

ordine_categorie_top10 = [
    cat for cat in ordine_categorie
    if cat in top10_categorie
]

fig_cat = px.bar(
    categorie_df,
    x="oos_rate",
    y="categoria_1_nome",
    orientation="h",
    color="ore_oos_medie",
    color_continuous_scale="OrRd",
    range_color=[OOS_ORE_MIN, OOS_ORE_MAX],
    category_orders={
        "categoria_1_nome": ordine_categorie_top10
    },
    labels={
        "oos_rate": "OOS rate",
        "categoria_1_nome": "Categoria",
        "ore_oos_medie": "Ore medie OOS"
    },
    height=500
)

fig_cat.update_layout(
    xaxis_tickformat=".0%",
    margin=dict(l=0, r=0, t=30, b=0)
)

# Asse X fisso
fig_cat.update_xaxes(
    range=[0, 0.60]
)


st.plotly_chart(fig_cat, use_container_width=True)

# GRAFICO 3

st.subheader("Andamento temporale di OOS e vendite")

col_trend1, col_trend2 = st.columns([2, 3])

with col_trend1:
    categoria_trend = st.selectbox(
        "Categoria",
        options=["Tutte"] + top10_categorie
    )

with col_trend2:
    date_range = st.slider(
        "Periodo",
        min_value=df_filtrato["data"].min().date(),
        max_value=df_filtrato["data"].max().date(),
        value=(
            df_filtrato["data"].min().date(),
            df_filtrato["data"].max().date()
        )
    )

df_trend = df_filtrato.copy()

if categoria_trend != "Tutte":
    df_trend = df_trend[
        df_trend["categoria_1_nome"] == categoria_trend
    ]

df_trend = df_trend[
    (df_trend["data"].dt.date >= date_range[0])
    &
    (df_trend["data"].dt.date <= date_range[1])
]

trend_df = (
    df_trend
    .groupby("data", as_index=False)
    .agg(
        oos_rate=("ore_oos", lambda x: (x > 0).mean()),
        vendite_totali=("vendite", "sum")
    )
)

fig_trend = make_subplots(
    specs=[[{"secondary_y": True}]]
)

fig_trend.add_trace(
    go.Scatter(
        x=trend_df["data"],
        y=trend_df["oos_rate"],
        name="OOS rate",
        mode="lines"
    ),
    secondary_y=False
)

fig_trend.add_trace(
    go.Scatter(
        x=trend_df["data"],
        y=trend_df["vendite_totali"],
        name="Vendite totali",
        mode="lines"
    ),
    secondary_y=True
)

fig_trend.update_yaxes(
    title_text="OOS rate",
    tickformat=".0%",
    showgrid=True,
    secondary_y=False
)

fig_trend.update_yaxes(
    title_text="Vendite totali",
    showgrid=False,
    secondary_y=True
)

fig_trend.update_layout(
    title="Andamento giornaliero: stockout e vendite",
    height=500,
    margin=dict(l=0, r=0, t=40, b=0),
    legend=dict(
        orientation="h",
        yanchor="bottom",
        y=1.02,
        xanchor="right",
        x=1
    )
)

st.plotly_chart(
    fig_trend,
    use_container_width=True,
    key="trend_chart"
)