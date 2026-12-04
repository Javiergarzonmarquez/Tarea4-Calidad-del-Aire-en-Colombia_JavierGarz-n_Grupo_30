# Análisis de la Calidad del Aire en Colombia (Promedio Anual)

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://tarea4-calidad-del-aire-en-colombiajaviergarz-ngrupo30-asct4f6.streamlit.app)

## Descripción del proyecto

Este proyecto presenta un dashboard interactivo desarrollado en Python con **Streamlit** para comunicar los resultados del Análisis Exploratorio de Datos (EDA) sobre la calidad del aire en Colombia entre 2011 y 2025. La aplicación permite explorar la evolución temporal, la distribución territorial y la validación estadística de los principales contaminantes atmosféricos sin mezclar unidades de medida ni incluir variables meteorológicas en los indicadores de concentración.

Para el análisis se utilizó el conjunto de datos **Calidad del Aire en Colombia (Promedio Anual)** publicado por el **IDEAM**, que reúne 30.665 registros originales y **16.727 mediciones únicas** tras la depuración de duplicados. Se eligió este dataset porque permite evaluar el comportamiento histórico de contaminantes críticos para la salud pública —con foco principal en el material particulado **PM10**— y comparar el desempeño entre autoridades ambientales y tipos de estaciones de monitoreo en todo el país.

El dashboard está organizado para facilitar tanto la lectura ejecutiva (con gráficos esenciales, conclusiones directas y narrativa no técnica) como la consulta detallada de datos filtrables por contaminante, departamento, tipo de estación y rango de años.

## Dashboard publicado

Accede a la aplicación interactiva en Streamlit Community Cloud:  
👉 **https://tarea4-calidad-del-aire-en-colombiajaviergarz-ngrupo30-asct4f6.streamlit.app**

## Capturas de pantalla del dashboard

![Captura del dashboard de Calidad del Aire en Colombia](Captura_Dashboard1.png)

![Captura del dashboard de Calidad del Aire en Colombia](Captura_Dashboard2.png)

![Captura del dashboard de Calidad del Aire en Colombia](Captura_Dashboard3.png)

![Captura del dashboard de Calidad del Aire en Colombia](Captura_Dashboard4.png)

![Captura del dashboard de Calidad del Aire en Colombia](Captura_Dashboard5.png)

## Hallazgos principales del EDA

* **Descenso en el promedio anual de PM10 con aumento de cobertura:** entre 2011 y 2016 el promedio anual de PM10 se mantuvo cerca de 43 µg/m³ y descendió hasta 26,7 µg/m³ en 2025. Sin embargo, el número de registros pasó de 143 en 2011 a 293 en 2025, por lo que esta baja no debe leerse como definitiva ni uniforme en todo el territorio.
* **Diferencias significativas entre autoridades ambientales:** las estaciones de la Secretaría Distrital de Ambiente (SDA) registran un promedio de PM10 más alto que las de la CAR (39,43 frente a 34,73 µg/m³), una diferencia estadísticamente significativa según la prueba t de Welch (*p* = 0,00004).
* **Presencia de episodios locales extremos:** se identificaron 97 posibles valores atípicos en PM10 (aproximadamente el 3 % de los 3.277 registros), con concentraciones que superan los 160 µg/m³ frente a un límite superior IQR de 70,6 µg/m³.
* **Monitoreo concentrado en estaciones fijas urbanas:** el 90,2 % de los registros (15.083) proviene de estaciones de tipo fija, agrupadas principalmente en grandes ciudades como Bogotá, Medellín y Cali.

## Instalación y ejecución local

Sigue estos pasos para clonar el repositorio y ejecutar el dashboard en tu computador.

### Requisitos previos

* **Python 3.9 o superior** instalado en el equipo.
* **Git** instalado (o la opción de descargar el proyecto en formato `.zip` desde GitHub).

#### Opción A: Descargar como archivo `.zip` (recomendada si no usas Git)

1. En la página principal de este repositorio en GitHub, haz clic en el botón verde **`<> Code`**.
2. Selecciona **`Download ZIP`** para descargar el proyecto comprimido.
3. Ubica el archivo `.zip` descargado en tu computador, haz clic derecho sobre él y elige **`Extraer todo...`** (o descomprímelo con tu programa habitual).
4. Abre la carpeta descomprimida y verifica que contenga estos tres archivos:
   * `app.py`
   * `requirements.txt`
   * `Calidad_del_Aire_en_Colombia_(Promedio_Anual)_20261020.csv`
5. Abre una terminal dentro de esa carpeta:
   * **En Windows:** haz clic en la barra de direcciones del Explorador de archivos, escribe `cmd` y presiona **Enter**.
   * **En macOS / Linux:** haz clic derecho dentro de la carpeta y selecciona **Abrir en terminal**.
   * **En Visual Studio Code:** abre la carpeta con **Archivo > Abrir carpeta...** y luego ve a **Terminal > Nueva terminal**.
6. Crear y activar un entorno virtual (opcional, recomendado):
     ```bash
   python -m venv venv
7. En Windows (PowerShell o CMD):
     ```bash
   venv\Scripts\activate
8. En caso de windows no puede cargar el archivo porque la ejecución de scripts esta deshabilitada debemos ejecutar estos dos comoandos uno tras del otro en la terminal 
(Este permiso solo dura mientras esa terminal esté abierta)
    ```bash
    Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process
    venv\Scripts\activate
9. Instalar las dependencias del proyecto:     
     ```bash
   python -m pip install -r requirements.txt
10. Ejecutar el dashboard con Streamlit:
      ```bash
    python -m streamlit run app.py
11. Abrir en el navegador:
    ```bash
    http://localhost:8501

#### Opción B: Clonar con Git
1. **Clonar el repositorio y entrar a la carpeta del proyecto:**
   
   ```bash
   git clone [https://github.com/TU-USUARIO/TU-REPOSITORIO.git] (https://github.com/Javiergarzonmarquez/Tarea4-Calidad-del-Aire-en-Colombia_JavierGarz-n_Grupo_30.git)
   cd Tarea4-Calidad-del-Aire-en-Colombia_JavierGarz-n_Grupo_30

## Estructura del repositorio

```text
├── app.py                                                         # Código principal del dashboard en Streamlit
├── Calidad_del_Aire_en_Colombia_(Promedio_Anual)_20261020.csv     # Dataset del IDEAM
├── requirements.txt                                               # Dependencias de Python
├── captura_dashboard.png                                          # Captura de pantalla del dashboard
└── README.md                                                      # Documentación del proyecto
