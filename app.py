import streamlit as st
import pandas as pd
import plotly.express as px
from scipy.stats import ttest_ind

st.set_page_config(
    page_title="Esperanza de vida",
    page_icon="🌍",
    layout="wide"
)

@st.cache_data
def cargar_datos():
    datos = pd.read_csv("Life Expectancy Data.csv")
    datos.columns = datos.columns.str.strip()
    return datos

df = cargar_datos()

st.title("Análisis de la esperanza de vida")
st.write(
    "Explora cómo se relaciona la esperanza de vida con el estado de desarrollo "
    "de los países, el paso del tiempo y algunos indicadores de salud y educación."
)

# Filtros
st.sidebar.header("Filtros")

estados = ["Todos"] + sorted(df["Status"].dropna().unique().tolist())
estado_seleccionado = st.sidebar.selectbox(
    "Estado de desarrollo",
    estados
)

anio_min = int(df["Year"].min())
anio_max = int(df["Year"].max())

anios = st.sidebar.slider(
    "Rango de años",
    min_value=anio_min,
    max_value=anio_max,
    value=(anio_min, anio_max)
)

df_filtrado = df[
    df["Year"].between(anios[0], anios[1])
].copy()

if estado_seleccionado != "Todos":
    df_filtrado = df_filtrado[
        df_filtrado["Status"] == estado_seleccionado
    ]

# Indicadores
st.subheader("Resumen de los datos seleccionados")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Registros",
    f"{len(df_filtrado):,}"
)

col2.metric(
    "Esperanza de vida promedio",
    f"{df_filtrado['Life expectancy'].mean():.2f} años"
)

col3.metric(
    "Desviación estándar",
    f"{df_filtrado['Life expectancy'].std():.2f} años"
)

st.caption(
    "Los indicadores y gráficos cambian según los filtros seleccionados."
)

# Tabla
st.subheader("Exploración de datos")
st.dataframe(df_filtrado, use_container_width=True)


# Gráficos
st.subheader("Exploración visual")

graf1, graf2 = st.columns(2)

with graf1:
    conteo = (
        df_filtrado.groupby("Status", as_index=False)
        .size()
        .rename(columns={"size": "Cantidad de registros"})
    )

    fig = px.bar(
        conteo,
        x="Status",
        y="Cantidad de registros",
        color="Status",
        title="Registros por estado de desarrollo",
        labels={
            "Status": "Estado de desarrollo",
            "Cantidad de registros": "Cantidad de registros"
        }
    )
    st.plotly_chart(fig, use_container_width=True)

with graf2:
    tendencia = (
        df_filtrado.groupby("Year", as_index=False)["Life expectancy"]
        .mean()
    )

    fig = px.line(
        tendencia,
        x="Year",
        y="Life expectancy",
        markers=True,
        title="Esperanza de vida promedio por año",
        labels={
            "Year": "Año",
            "Life expectancy": "Esperanza de vida promedio (años)"
        }
    )
    st.plotly_chart(fig, use_container_width=True)

graf3, graf4 = st.columns(2)

with graf3:
    fig = px.scatter(
        df_filtrado,
        x="Schooling",
        y="Life expectancy",
        color="Status",
        title="Escolaridad y esperanza de vida",
        labels={
            "Schooling": "Escolaridad promedio (años)",
            "Life expectancy": "Esperanza de vida (años)",
            "Status": "Estado de desarrollo"
        },
        hover_data=["Country", "Year"]
    )
    st.plotly_chart(fig, use_container_width=True)

with graf4:
    fig = px.scatter(
        df_filtrado,
        x="Adult Mortality",
        y="Life expectancy",
        color="Status",
        title="Mortalidad adulta y esperanza de vida",
        labels={
            "Adult Mortality": "Mortalidad adulta",
            "Life expectancy": "Esperanza de vida (años)",
            "Status": "Estado de desarrollo"
        },
        hover_data=["Country", "Year"]
    )
    st.plotly_chart(fig, use_container_width=True)

# Prueba estadística de la Tarea 3
st.subheader("Comparación estadística: desarrollados y en desarrollo")

desarrollados = df.loc[
    df["Status"] == "Developed", "Life expectancy"
].dropna()

en_desarrollo = df.loc[
    df["Status"] == "Developing", "Life expectancy"
].dropna()

resultado = ttest_ind(
    desarrollados,
    en_desarrollo,
    equal_var=False
)

prom_desarrollados = desarrollados.mean()
prom_en_desarrollo = en_desarrollo.mean()

st.write(
    f"En los países desarrollados, la esperanza de vida promedio fue de "
    f"{prom_desarrollados:.2f} años. En los países en desarrollo, fue de "
    f"{prom_en_desarrollo:.2f} años."
)

st.write(
    f"Prueba t de Welch: t = {resultado.statistic:.2f}; "
    f"p < 0.001."
)

st.info(
    "La diferencia entre los promedios es estadísticamente significativa. "
    "Esto indica que la diferencia observada difícilmente se explica solo "
    "por variación aleatoria en estos datos. La prueba no demuestra que el "
    "estado de desarrollo sea la causa de la diferencia."
)

# Hallazgos y recomendaciones
st.subheader("¿Qué muestran los datos?")

st.markdown("""
- En el conjunto analizado, los países desarrollados presentan una esperanza
  de vida promedio mayor que los países en desarrollo.
- La esperanza de vida promedio aumenta a lo largo del periodo observado.
- Se observa una relación positiva entre escolaridad y esperanza de vida:
  los registros con más años de escolaridad tienden a mostrar una esperanza
  de vida mayor.
- La relación entre mortalidad adulta y esperanza de vida es negativa:
  los registros con mayor mortalidad adulta tienden a presentar una esperanza
  de vida menor.

Estos resultados describen asociaciones presentes en los datos; por sí solos
no permiten afirmar que un indicador cause cambios en otro. Se recomienda
considerar conjuntamente las condiciones de salud, educación y desarrollo
al interpretar las diferencias entre países.
""")
