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
    "Desarrollado": "#1f77b4",
    "En desarrollo": "#ff7f0e"
}

# Traducción de las columnas del conjunto de datos
NOMBRES_COLUMNAS = {
    "Country": "País",
    "Year": "Año",
    "Status": "Estado de desarrollo",
    "Life expectancy": "Esperanza de vida",
    "Adult Mortality": "Mortalidad adulta",
    "infant deaths": "Muertes infantiles",
    "Alcohol": "Consumo de alcohol",
    "percentage expenditure": "Gasto porcentual en salud",
    "Hepatitis B": "Hepatitis B",
    "Measles": "Sarampión",
    "BMI": "Índice de masa corporal",
    "under-five deaths": "Muertes de menores de cinco años",
    "Polio": "Polio",
    "Total expenditure": "Gasto total en salud",
    "Diphtheria": "Difteria",
    "HIV/AIDS": "VIH/SIDA",
    "GDP": "Producto interno bruto (PIB)",
    "Population": "Población",
    "thinness 1-19 years": "Delgadez entre 1 y 19 años",
    "thinness 5-9 years": "Delgadez entre 5 y 9 años",
    "Income composition of resources": "Índice de composición de ingresos",
    "Schooling": "Escolaridad"
}

# Traducción de las categorías
NOMBRES_ESTADOS = {
    "Developed": "Desarrollado",
    "Developing": "En desarrollo"
}

COLORES_ESTADOS = {
    "Desarrollado": "#1f77b4",
    "En desarrollo": "#ff7f0e"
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

# Título y descripción
st.title("Análisis de esperanza de vida – Life Expectancy Data")

st.write(
    "Este dashboard presenta un análisis del conjunto de datos "
    "Life Expectancy Data, que reúne información de diferentes países "
    "entre 2000 y 2015. Se explora el comportamiento de la esperanza "
    "de vida y su relación con indicadores de salud, educación y "
    "estado de desarrollo."
)

# Filtros
st.sidebar.header("Filtros")

estados = {
    "Todos": "Todos",
    "Desarrollado": "Developed",
    "En desarrollo": "Developing"
}

estado_seleccionado = st.sidebar.selectbox(
    "Estado de desarrollo",
    list(estados.keys())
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
    estado_original = estados[estado_seleccionado]

    df_filtrado = df_filtrado[
        df_filtrado["Status"] == estado_original
    ]

# Validación de filtros
if df_filtrado.empty:
    st.warning(
        "No hay datos disponibles para los filtros seleccionados. "
        "Modifica el estado de desarrollo o el rango de años."
    )
    st.stop()

# Copia para mostrar categorías en español
df_grafico = df_filtrado.copy()

df_grafico["Status"] = df_grafico["Status"].replace(
    NOMBRES_ESTADOS
)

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
    "La desviación estándar indica qué tanto se dispersan los valores "
    "de esperanza de vida con respecto al promedio. Un valor mayor "
    "representa una mayor variación entre los registros."
)

st.caption(
    "Los indicadores y gráficos de esta sección se actualizan de acuerdo "
    "con los filtros seleccionados. Cada registro corresponde a un país "
    "en un año determinado."
)

# Tabla
st.subheader("Exploración de los datos")

df_tabla = df_filtrado.copy()

df_tabla["Status"] = df_tabla["Status"].replace(
    NOMBRES_ESTADOS
)

df_tabla = df_tabla.rename(
    columns=NOMBRES_COLUMNAS
)

st.dataframe(
    df_tabla,
    use_container_width=True
)

# Información dinámica
st.subheader("Datos destacados")

# Correlación entre escolaridad y esperanza de vida
correlacion_escolaridad = df_filtrado[
    ["Schooling", "Life expectancy"]
].dropna()

if (
    len(correlacion_escolaridad) >= 2
    and correlacion_escolaridad["Schooling"].nunique() > 1
    and correlacion_escolaridad["Life expectancy"].nunique() > 1
):
    valor_correlacion = correlacion_escolaridad["Schooling"].corr(
        correlacion_escolaridad["Life expectancy"]
    )

    st.info(
        f"La correlación entre escolaridad y esperanza de vida "
        f"en los datos seleccionados es de {valor_correlacion:.2f}."
    )
else:
    st.info(
        "No hay suficientes datos para calcular la correlación "
        "entre escolaridad y esperanza de vida."
    )

# Correlación entre mortalidad adulta y esperanza de vida
correlacion_mortalidad = df_filtrado[
    ["Adult Mortality", "Life expectancy"]
].dropna()

if (
    len(correlacion_mortalidad) >= 2
    and correlacion_mortalidad["Adult Mortality"].nunique() > 1
    and correlacion_mortalidad["Life expectancy"].nunique() > 1
):
    valor_correlacion_mortalidad = correlacion_mortalidad[
        "Adult Mortality"
    ].corr(correlacion_mortalidad["Life expectancy"])

    st.info(
        f"La correlación entre mortalidad adulta y esperanza de vida "
        f"en los datos seleccionados es de "
        f"{valor_correlacion_mortalidad:.2f}."
    )
else:
    st.info(
        "No hay suficientes datos para calcular la correlación "
        "entre mortalidad adulta y esperanza de vida."
    )

st.caption(
    "La correlación muestra la dirección y la intensidad de la relación "
    "entre dos variables. Una correlación positiva indica que ambas "
    "tienden a aumentar juntas, mientras que una negativa indica que "
    "cuando una aumenta, la otra tiende a disminuir. Esto no demuestra "
    "que una variable sea la causa de la otra."
)

# Diferencia entre promedios por estado
promedios_estado = df_filtrado.groupby("Status")[
    "Life expectancy"
].mean()

if (
    "Developed" in promedios_estado.index
    and "Developing" in promedios_estado.index
):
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
        df_grafico.groupby("Status", as_index=False)["Life expectancy"]
        .mean()
    )

    fig = px.bar(
        promedios,
        x="Status",
        y="Life expectancy",
        color="Status",
        color_discrete_map=COLORES_ESTADOS,
        title="Esperanza de vida promedio por estado de desarrollo",
        labels={
            "Status": "Estado de desarrollo",
            "Life expectancy": "Esperanza de vida promedio (años)"
        }
    )

    st.plotly_chart(fig, use_container_width=True)

with graf2:
    tendencia = (
        df_grafico.groupby("Year", as_index=False)["Life expectancy"]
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
        df_grafico,
        x="Schooling",
        y="Life expectancy",
        color="Status",
        color_discrete_map=COLORES_ESTADOS,
        title="Escolaridad y esperanza de vida",
        labels={
            "Schooling": "Escolaridad promedio (años)",
            "Life expectancy": "Esperanza de vida (años)",
            "Status": "Estado de desarrollo"
        },
        hover_data=["Country", "Year"]
    )

    st.plotly_chart(fig, use_container_width=True)

    st.caption(
        "La escolaridad representa los años promedio de educación. "
        "El gráfico permite observar cómo se relaciona este indicador "
        "con la esperanza de vida."
    )

with graf4:
    fig = px.scatter(
        df_grafico,
        x="Adult Mortality",
        y="Life expectancy",
        color="Status",
        color_discrete_map=COLORES_ESTADOS,
        title="Mortalidad adulta y esperanza de vida",
        labels={
            "Adult Mortality": "Mortalidad adulta",
            "Life expectancy": "Esperanza de vida (años)",
            "Status": "Estado de desarrollo"
        },
        hover_data=["Country", "Year"]
    )

    st.plotly_chart(fig, use_container_width=True)

    st.caption(
        "La mortalidad adulta es un indicador relacionado con la "
        "probabilidad de morir entre los 15 y los 60 años. El gráfico "
        "permite observar cómo se relaciona este indicador con la "
        "esperanza de vida."
    )

# Distribución de la esperanza de vida
st.subheader("Distribución de la esperanza de vida")

fig = px.box(
    df_grafico,
    x="Status",
    y="Life expectancy",
    color="Status",
    color_discrete_map=COLORES_ESTADOS,
    title="Distribución de la esperanza de vida por estado de desarrollo",
    labels={
        "Status": "Estado de desarrollo",
        "Life expectancy": "Esperanza de vida (años)"
    }
)

st.plotly_chart(fig, use_container_width=True)

# Prueba estadística de la Tarea 3
st.subheader("Validación estadística")

st.write(
    "La prueba de Welch compara la esperanza de vida promedio entre "
    "los países desarrollados y los países en desarrollo."
)

st.info(
    "Esta prueba se calcula con todos los registros del conjunto de "
    "datos, por lo que sus resultados no cambian al modificar los filtros. "
    "La narrativa general del análisis también se mantiene igual."
)

with st.expander("Consultar resultados de la prueba de Welch"):
    estadistico, valor_p, prom_desarrollados, prom_en_desarrollo = (
        calcular_prueba_welch(df)
    )

    st.write(
        f"Esperanza de vida promedio en países desarrollados: "
        f"{prom_desarrollados:.2f} años."
    )

    st.write(
        f"Esperanza de vida promedio en países en desarrollo: "
        f"{prom_en_desarrollo:.2f} años."
    )

    if valor_p < 0.001:
        texto_p = "p < 0.001"
    else:
        texto_p = f"p = {valor_p:.4f}"

    st.write(
        f"Estadístico t: {estadistico:.2f}"
    )

    st.write(
        f"Valor p: {texto_p}"
    )

    if valor_p < 0.05:
        st.write(
            "El resultado indica una diferencia estadísticamente "
            "significativa entre los promedios comparados, bajo los "
            "supuestos de la prueba."
        )
    else:
        st.write(
            "El resultado no muestra evidencia estadística suficiente "
            "para afirmar que existe una diferencia entre los promedios."
        )

    st.caption(
        "Precaución en la interpretación: cada registro corresponde a "
        "un país en un año y algunos países aparecen en varios años. "
        "Por esta razón, las observaciones pueden no ser independientes. "
        "Esta situación puede afectar uno de los supuestos de la prueba "
        "de Welch, por lo que el resultado debe interpretarse con precaución."
    )

# Hallazgos y recomendaciones
st.subheader("Acerca del análisis")

st.markdown("""
### ¿Qué se analizó?

Se analizaron datos sobre la esperanza de vida de diferentes países
durante el periodo comprendido entre 2000 y 2015. La información
incluye aspectos relacionados con la salud, la educación y las
condiciones de desarrollo de cada país. El propósito fue identificar
cómo se comporta la esperanza de vida y qué relaciones presenta
con otros indicadores.

### ¿Qué se encontró?

Los resultados muestran que los países desarrollados presentan una
esperanza de vida promedio mayor que los países en desarrollo.
También se observa que, entre 2000 y 2015, la esperanza de vida
promedio aumentó aproximadamente 4.87 años.

Por otra parte, se encontró una relación positiva entre los años
de escolaridad y la esperanza de vida, con una correlación de
aproximadamente 0.75. Esto indica que los países con mayores niveles
de escolaridad tienden a presentar una esperanza de vida más alta.

Asimismo, se identificó una relación negativa entre la mortalidad
adulta y la esperanza de vida, con una correlación aproximada de
-0.70. Esto significa que los registros con mayores valores de
mortalidad adulta tienden a presentar menores valores de esperanza
de vida.

### ¿Qué significa?

Los resultados permiten observar que la esperanza de vida presenta
diferencias entre países y que mantiene relaciones con indicadores
de educación y salud. Sin embargo, estas relaciones no demuestran
que un indicador sea la causa directa de los cambios en la esperanza
de vida, ya que también pueden intervenir otros factores.

### ¿Qué se recomienda?

Se propone evaluar acciones orientadas al fortalecimiento del acceso
a la educación y a los servicios de salud, teniendo en cuenta las
diferencias observadas entre los países.

También se recomienda considerar el seguimiento periódico de los
indicadores de salud, educación y bienestar como una alternativa
para identificar necesidades y apoyar la toma de decisiones.

Estas acciones se presentan como opciones que podrían evaluarse
en futuros análisis. Los resultados del presente estudio no permiten
afirmar que su aplicación produzca directamente un aumento en la
esperanza de vida.
""")

