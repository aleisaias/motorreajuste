
import io
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px

st.set_page_config(page_title="Motor de Análise de Reajuste", page_icon="📈", layout="wide")

PURPLE = "#6A5ACD"
DARK_PURPLE = "#4B0082"

st.title("📈 Motor de Análise de Reajuste – 2025/2026")
st.caption("Filtros por Modal, Campus e Curso para avaliar **Reajuste 2025**, **Target 2026** e **Reajuste 2026**.")

@st.cache_data(show_spinner=False)
def load_excel(uploaded):
    df = pd.read_excel(uploaded, sheet_name=0)
    df.columns = [c.strip() for c in df.columns]
    return df

uploaded_file = st.file_uploader("Envie o arquivo Excel (MotorStreamlit_Reajuste.xlsx)", type=["xlsx"]) 
if uploaded_file is None:
    st.warning("⚠️ Envie o arquivo para começar.")
    st.stop()

df = load_excel(uploaded_file)

required_cols = ['Marca','Modal','Campus','Curso','% Conv 25.1','Reajuste 2025','Target 2026','Reajuste 2026']
missing = [c for c in required_cols if c not in df.columns]
if missing:
    st.error(f"Colunas faltando: {missing}")
    st.stop()

with st.sidebar:
    st.header("🔎 Filtros")
    marcas = st.multiselect("Marca", sorted(df['Marca'].dropna().unique()))
    df_f = df[df['Marca'].isin(marcas)] if marcas else df.copy()
    modais = st.multiselect("Modal", sorted(df_f['Modal'].dropna().unique()))
    if modais: df_f = df_f[df_f['Modal'].isin(modais)]
    campi = st.multiselect("Campus", sorted(df_f['Campus'].dropna().unique()))
    if campi: df_f = df_f[df_f['Campus'].isin(campi)]
    cursos = st.multiselect("Curso", sorted(df_f['Curso'].dropna().unique()))
    if cursos: df_f = df_f[df_f['Curso'].isin(cursos)]
    agg_choice = st.selectbox("Agregação", ["Média","Mediana"], index=0)

agg_fn = np.nanmean if agg_choice=="Média" else np.nanmedian
r25 = agg_fn(df_f['Reajuste 2025'])*100
r26 = agg_fn(df_f['Reajuste 2026'])*100
t26 = agg_fn(df_f['Target 2026'])*100
gap_target = r26 - t26
gap_25 = r26 - r25

c1,c2,c3,c4 = st.columns(4)
c1.metric("Reajuste 2025", f"{r25:.1f}%")
c2.metric("Target 2026", f"{t26:.1f}%")
c3.metric("Reajuste 2026", f"{r26:.1f}%")
c4.metric("Gap 26 - Target", f"{gap_target:.1f} pp", delta=f"{gap_25:.1f} pp vs 2025")

df_view = df_f.copy()
df_view['Gap 26 - Target (pp)'] = (df_view['Reajuste 2026'] - df_view['Target 2026'])*100
df_view['Gap 26 - 2025 (pp)'] = (df_view['Reajuste 2026'] - df_view['Reajuste 2025'])*100

st.dataframe(df_view)

st.subheader("📊 Gráficos")
fig1 = px.scatter(df_f, x='Reajuste 2025', y='Reajuste 2026', color='Marca',
                  hover_data=['Modal','Campus','Curso'], trendline='ols',
                  title='Reajuste 2025 vs Reajuste 2026')
st.plotly_chart(fig1, use_container_width=True)
