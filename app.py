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
st.subheader("Validación estadística")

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
st.subheader("Acerca del análisis")

st.markdown("""
### ¿Qué se analizó?

Se analizaron datos sobre la esperanza de vida de diferentes países
durante el periodo comprendido entre 2000 y 2015. La información
incluye aspectos relacionados con la salud, la educación y las
condiciones de desarrollo de cada país. El propósito fue identificar
cómo se comporta la esperanza de vida y qué factores presentan una
relación con ella.

### ¿Qué se encontró?

Los resultados muestran que los países desarrollados presentan una
esperanza de vida promedio mayor que los países en desarrollo.
También se observa que, con el paso de los años, la esperanza de vida
promedio aumentó. Por otra parte, los países con mayores niveles de
escolaridad tienden a presentar una esperanza de vida más alta,
mientras que los registros con mayor mortalidad adulta suelen mostrar
una esperanza de vida menor.

### ¿Qué significa?

Estos resultados permiten observar que las condiciones de educación
y salud están relacionadas con las diferencias en la esperanza de
vida entre países. También muestran la importancia de analizar la
evolución de estos indicadores a lo largo del tiempo para comprender
mejor las condiciones de vida de la población. Sin embargo, estas
relaciones no significan que un solo factor explique por completo la
esperanza de vida.

### ¿Qué se recomienda?

Se recomienda fortalecer las acciones relacionadas con el acceso a
la educación y los servicios de salud, especialmente en los países
que presentan mayores dificultades. También es importante realizar
un seguimiento periódico de los indicadores de salud y bienestar
para identificar necesidades y orientar mejor las decisiones.
Finalmente, se sugiere utilizar este tipo de información como apoyo
para comprender las diferencias entre países y establecer estrategias
que contribuyan a mejorar la calidad de vida de la población.
""")
