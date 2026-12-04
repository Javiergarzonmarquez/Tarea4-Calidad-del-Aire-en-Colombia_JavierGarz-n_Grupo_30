# Análisis de la Calidad del Aire en Colombia (Promedio Anual)

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://tarea4-calidad-del-aire-en-colombiajaviergarz-ngrupo30-asct4f6.streamlit.app)

## Descripción del proyecto

Este proyecto presenta un dashboard interactivo desarrollado en Python con **Streamlit** para comunicar los resultados del Análisis Exploratorio de Datos (EDA) sobre la calidad del aire en Colombia entre 2011 y 2025. La aplicación permite explorar la evolución temporal, la distribución territorial y la validación estadística de los principales contaminantes atmosféricos sin mezclar unidades de medida ni incluir variables meteorológicas en los indicadores de concentración.

Para el análisis se utilizó el conjunto de datos **Calidad del Aire en Colombia (Promedio Anual)** publicado por el **IDEAM**, que reúne 30.665 registros originales y **16.727 mediciones únicas** tras la depuración de duplicados. Se eligió este dataset porque permite evaluar el comportamiento histórico de contaminantes críticos para la salud pública —con foco principal en el material particulado **PM10**— y comparar el desempeño entre autoridades ambientales y tipos de estaciones de monitoreo en todo el país.

El dashboard está organizado para facilitar tanto la lectura ejecutiva (con gráficos esenciales, conclusiones directas y narrativa no técnica) como la consulta detallada de datos filtrables por contaminante, departamento, tipo de estación y rango de años.

## Dashboard publicado

Accede a la aplicación interactiva en Streamlit Community Cloud:  
👉 **https://tarea4-calidad-del-aire-en-colombiajaviergarz-ngrupo30-asct4f6.streamlit.app**

## Captura de pantalla del dashboard

![Captura del dashboard de Calidad del Aire en Colombia](Captura Dashboard 1.png)

![Captura del dashboard de Calidad del Aire en Colombia](captura_dashboard 2.png)
![Captura del dashboard de Calidad del Aire en Colombia](captura_dashboard 3.png)
![Captura del dashboard de Calidad del Aire en Colombia](captura_dashboard 4.png)
![Captura del dashboard de Calidad del Aire en Colombia](captura_dashboard 5.png)

## Hallazgos principales del EDA

* **Descenso en el promedio anual de PM10 con aumento de cobertura:** entre 2011 y 2016 el promedio anual de PM10 se mantuvo cerca de 43 µg/m³ y descendió hasta 26,7 µg/m³ en 2025. Sin embargo, el número de registros pasó de 143 en 2011 a 293 en 2025, por lo que esta baja no debe leerse como definitiva ni uniforme en todo el territorio.
* **Diferencias significativas entre autoridades ambientales:** las estaciones de la Secretaría Distrital de Ambiente (SDA) registran un promedio de PM10 más alto que las de la CAR (39,43 frente a 34,73 µg/m³), una diferencia estadísticamente significativa según la prueba t de Welch (*p* = 0,00004).
* **Presencia de episodios locales extremos:** se identificaron 97 posibles valores atípicos en PM10 (aproximadamente el 3 % de los 3.277 registros), con concentraciones que superan los 160 µg/m³ frente a un límite superior IQR de 70,6 µg/m³.
* **Monitoreo concentrado en estaciones fijas urbanas:** el 90,2 % de los registros (15.083) proviene de estaciones de tipo fija, agrupadas principalmente en grandes ciudades como Bogotá, Medellín y Cali.

## Estructura del repositorio

```text
├── app.py                                                         # Código principal del dashboard en Streamlit
├── Calidad_del_Aire_en_Colombia_(Promedio_Anual)_20261020.csv     # Dataset del IDEAM
├── requirements.txt                                               # Dependencias de Python
├── captura_dashboard.png                                          # Captura de pantalla del dashboard
└── README.md                                                      # Documentación del proyecto
