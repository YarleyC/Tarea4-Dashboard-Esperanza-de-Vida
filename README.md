# Análisis de la esperanza de vida

Este proyecto presenta un dashboard interactivo elaborado en Streamlit a partir del conjunto de datos *Life Expectancy Data*. El análisis explora la esperanza de vida de diferentes países y su relación con el estado de desarrollo, el año, la escolaridad y la mortalidad adulta.

Se seleccionó este conjunto de datos porque contiene información sobre indicadores de salud, educación y condiciones de desarrollo de diferentes países durante el periodo 2000-2015. Estos datos permiten analizar cómo se comporta la esperanza de vida e identificar relaciones entre diferentes variables que pueden ayudar a comprender las diferencias entre países.

El dashboard permite filtrar los datos por estado de desarrollo y rango de años. Los indicadores y gráficos se actualizan de acuerdo con los filtros seleccionados. También se incluye una comparación estadística entre países desarrollados y países en desarrollo, junto con una explicación sencilla de sus resultados.

## Captura del dashboard

![Dashboard de esperanza de vida](captura_dashboard.png)

## Dashboard publicado

[Consultar dashboard interactivo](https://tarea4-dashboard-esperanza-de-vida-c65pwygrmed7ez6pp6mlgc.streamlit.app/)

## Hallazgos principales

- La esperanza de vida promedio es mayor en los registros de países desarrollados que en los de países en desarrollo.
- La esperanza de vida promedio presenta un aumento durante el periodo analizado.
- Se observa una relación positiva entre escolaridad y esperanza de vida.
- Se observa una relación negativa entre mortalidad adulta y esperanza de vida.

Estos hallazgos muestran asociaciones en los datos y no demuestran, por sí solos, relaciones de causa y efecto.

## Ejecutar el dashboard en el equipo

1. Instalar Python en el equipo.
2. Descargar o clonar el repositorio de GitHub.
3. Abrir la terminal en la carpeta del proyecto, donde se encuentran los archivos.
4. Verificar que en la carpeta se encuentren los siguientes archivos:
- app.py
- requirements.txt
- Life Expectancy Data.csv
5. Instalar las dependencias necesarias:

   ```bash
   py -m pip install -r requirements.txt
6. Iniciar el dashboard ejecutando:

   ```bash
   py -m streamlit run app.py
   
7. Esperar a que Streamlit inicie la aplicación y abra el dashboard en el navegador. Si no se abre automáticamente, copiar la dirección local que aparece en la terminal y pegarla en el navegador

## Información académica

- **Estudiante:** Yarley Calderón Quintero.
- **Curso:** Programación para el Análisis de Datos.
- **Universidad:** Universidad Nacional Abierta y a Distancia (UNAD).
- **Fecha:** 06/12/2026.
