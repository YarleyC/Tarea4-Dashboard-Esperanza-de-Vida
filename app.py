import streamlit as st
import pandas as pd
import plotly.express as px
from scipy.stats import ttest_ind

st.set_page_config(
    page_title="Esperanza de vida",
    page_icon="🌍",
    layout="wide"
)

COLORES = {
    "Developed": "#1f77b4",
    "Developing": "#ff7f0e"
}


@st.cache_data
def cargar_datos():
    datos = pd.read_csv("Life Expectancy Data.csv")
    datos.columns = datos.columns.str.strip()
    return datos


@st.cache_data
def calcular_prueba_welch(datos):
    desarrollados = datos.loc[
        datos["Status"] == "Developed", "Life expectancy"
    ].dropna()

    en_desarrollo = datos.loc[
        datos["Status"] == "Developing", "Life expectancy"
    ].dropna()

    resultado = ttest_ind(
        desarrollados,
        en_desarrollo,
        equal_var=False
    )

    return (
        resultado.statistic,
        resultado.pvalue,
        desarrollados.mean(),
        en_desarrollo.mean()
    )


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
]

if estado_seleccionado != "Todos":
    df_filtrado = df_filtrado[
        df_filtrado["Status"] == estado_seleccionado
    ]

# Validación de filtros
if df_filtrado.empty:
    st.warning("No hay datos disponibles para los filtros seleccionados.")
    st.stop()

# Indicadores
st.subheader("Resumen de los datos seleccionados")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Registros",
    f"{len(df_filtrado):,}"
)

promedio = df_filtrado["Life expectancy"].mean()
desviacion = df_filtrado["Life expectancy"].std()

col2.metric(
    "Esperanza de vida promedio",
    f"{promedio:.2f} años"
)

col3.metric(
    "Desviación estándar",
    f"{desviacion:.2f} años" if pd.notna(desviacion) else "No disponible"
)

st.caption(
    "Los indicadores y gráficos cambian según los filtros seleccionados."
)

# Tabla
st.subheader("Exploración de datos")
st.dataframe(df_filtrado, use_container_width=True)

# Información dinámica
st.subheader("Datos destacados")

correlacion = df_filtrado[
    ["Schooling", "Life expectancy"]
].dropna()

if (
    len(correlacion) >= 2
    and correlacion["Schooling"].nunique() > 1
    and correlacion["Life expectancy"].nunique() > 1
):
    valor_correlacion = correlacion["Schooling"].corr(
        correlacion["Life expectancy"]
    )

    st.info(
        f"La relación entre escolaridad y esperanza de vida "
        f"en los datos seleccionados presenta una correlación de "
        f"{valor_correlacion:.2f}."
    )
else:
    st.info(
        "No hay suficientes datos para calcular la relación "
        "entre escolaridad y esperanza de vida."
    )

promedios_estado = df_filtrado.groupby("Status")[
    "Life expectancy"
].mean()

if "Developed" in promedios_estado.index and "Developing" in promedios_estado.index:
    diferencia = (
        promedios_estado["Developed"]
        - promedios_estado["Developing"]
    )

    st.info(
        f"En los datos seleccionados, la esperanza de vida promedio "
        f"de los países desarrollados supera en {diferencia:.2f} años "
        f"a la de los países en desarrollo."
    )

# Gráficos
st.subheader("Visualizaciones")

graf1, graf2 = st.columns(2)

with graf1:
    promedios = (
        df_filtrado.groupby("Status", as_index=False)["Life expectancy"]
        .mean()
    )

    fig = px.bar(
        promedios,
        x="Status",
        y="Life expectancy",
        color="Status",
        color_discrete_map=COLORES,
        title="Esperanza de vida promedio por estado de desarrollo",
        labels={
            "Status": "Estado de desarrollo",
            "Life expectancy": "Esperanza de vida promedio (años)"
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
        color="Status",
        color_discrete_map=COLORES,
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
        color_discrete_map=COLORES,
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
        color_discrete_map=COLORES,
        title="Mortalidad adulta y esperanza de vida",
        labels={
            "Adult Mortality": "Mortalidad adulta",
            "Life expectancy": "Esperanza de vida (años)",
            "Status": "Estado de desarrollo"
        },
        hover_data=["Country", "Year"]
    )

    st.plotly_chart(fig, use_container_width=True)

# Distribución de la esperanza de vida
st.subheader("Distribución de la esperanza de vida")

fig = px.box(
    df_filtrado,
    x="Status",
    y="Life expectancy",
    color="Status",
    color_discrete_map=COLORES,
    title="Distribución de la esperanza de vida por estado de desarrollo",
    labels={
        "Status": "Estado de desarrollo",
        "Life expectancy": "Esperanza de vida (años)"
    }
)

st.plotly_chart(fig, use_container_width=True)

# Prueba estadística de la Tarea 3
st.subheader("Validación estadística")

estadistico, valor_p, prom_desarrollados, prom_en_desarrollo = (
    calcular_prueba_welch(df)
)

st.write(
    f"En los países desarrollados, la esperanza de vida promedio fue de "
    f"{prom_desarrollados:.2f} años. En los países en desarrollo, fue de "
    f"{prom_en_desarrollo:.2f} años."
)

if valor_p < 0.001:
    texto_p = "p < 0.001"
else:
    texto_p = f"p = {valor_p:.4f}"

st.write(
    f"Prueba t de Welch: t = {estadistico:.2f}; {texto_p}."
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
promedio aumentó. Por otra parte, se encontró una relación positiva
entre los años de escolaridad y la esperanza de vida,
con un valor de correlación de 0.75. Esto significa
que, en los datos analizados, los países con mayores
niveles de escolaridad suelen presentar una esperanza
de vida más alta.

Este resultado muestra que la educación y la esperanza
de vida están relacionadas, aunque no significa que
una sea la causa directa de la otra. Por esta razón,
se recomienda tener en cuenta ambos indicadores al
analizar las condiciones de bienestar de los países
y orientar futuras decisiones relacionadas con la
educación y la salud.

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

