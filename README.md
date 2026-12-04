# Análisis de la Calidad del Aire en Colombia (Promedio Anual)

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://tarea4-calidad-del-aire-en-colombiajaviergarz-ngrupo30-asct4f6.streamlit.app)

## Descripción del proyecto

Este proyecto presenta un dashboard interactivo desarrollado en Python con **Streamlit** para comunicar los resultados del Análisis Exploratorio de Datos (EDA) sobre la calidad del aire en Colombia entre 2011 y 2025. La aplicación permite explorar la evolución temporal, la distribución territorial y la validación estadística de los principales contaminantes atmosféricos sin mezclar unidades de medida ni incluir variables meteorológicas en los indicadores de concentración.

Para el análisis se utilizó el conjunto de datos **Calidad del Aire en Colombia (Promedio Anual)** publicado por el **IDEAM**, que reúne 30.665 registros originales y **16.727 mediciones únicas** tras la depuración de duplicados. Se eligió este dataset porque permite evaluar el comportamiento histórico de contaminantes críticos para la salud pública —con foco principal en el material particulado **PM10**— y comparar el desempeño entre autoridades ambientales y tipos de estaciones de monitoreo en todo el país.

El dashboard está organizado para facilitar tanto la lectura ejecutiva (con gráficos esenciales, conclusiones directas y narrativa no técnica) como la consulta detallada de datos filtrables por contaminante, departamento, tipo de estación y rango de años.

## Dashboard publicado

Accede a la aplicación interactiva en Streamlit Community Cloud:  
👉 **[https://tarea4-calidad-del-aire-en-colombiajaviergarz-ngrupo30-asct4f6.streamlit.app](https://tarea4-calidad-del-aire-en-colombiajaviergarz-ngrupo30-asct4f6.streamlit.app)**

## Capturas de pantalla del dashboard

![Vista 1 del dashboard de Calidad del Aire en Colombia](Captura_Dashboard1.png)

![Vista 2 del dashboard de Calidad del Aire en Colombia](Captura_Dashboard2.png)

![Vista 3 del dashboard de Calidad del Aire en Colombia](Captura_Dashboard3.png)

![Vista 4 del dashboard de Calidad del Aire en Colombia](Captura_Dashboard4.png)

![Vista 5 del dashboard de Calidad del Aire en Colombia](Captura_Dashboard5.png)

## Hallazgos principales del EDA

* **Descenso en el promedio anual de PM10 con aumento de cobertura:** entre 2011 y 2016 el promedio anual de PM10 se mantuvo cerca de 43 µg/m³ y descendió hasta 26,7 µg/m³ en 2025. Sin embargo, el número de registros pasó de 143 en 2011 a 293 en 2025, por lo que esta baja no debe leerse como definitiva ni uniforme en todo el territorio.
* **Diferencias significativas entre autoridades ambientales:** las estaciones de la Secretaría Distrital de Ambiente (SDA) registran un promedio de PM10 más alto que las de la CAR (39,43 frente a 34,73 µg/m³), una diferencia estadísticamente significativa según la prueba t de Welch (*p* = 0,00004).
* **Presencia de episodios locales extremos:** se identificaron 97 posibles valores atípicos en PM10 (aproximadamente el 3 % de los 3.277 registros), con concentraciones que superan los 160 µg/m³ frente a un límite superior IQR de 70,6 µg/m³.
* **Monitoreo concentrado en estaciones fijas urbanas:** el 90,2 % de los registros (15.083) proviene de estaciones de tipo fija, agrupadas principalmente en grandes ciudades como Bogotá, Medellín y Cali.

## Instalación y ejecución local

Sigue estos pasos para descargar y ejecutar el dashboard en tu computador.

### Requisitos previos

* **Python 3.9 o superior** instalado en el equipo.
* **Git** instalado (opcional; también puedes descargar el proyecto en formato `.zip` desde GitHub).

### Paso 1: Obtener los archivos del proyecto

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

6. Crear y activar un entorno virtual (opcional, recomendado)

```bash
python -m venv venv
```

* **En Windows (PowerShell o CMD):**
  ```bash
  venv\Scripts\activate
  ```
  *Nota para Windows PowerShell:* si aparece un error indicando que la ejecución de scripts está deshabilitada, ejecuta estos dos comandos uno tras otro en la terminal (el permiso solo dura mientras esa ventana esté abierta):
  ```powershell
  Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process
  venv\Scripts\activate
  ```
* **En macOS / Linux:**
  ```bash
  source venv/bin/activate
  ```

7. Instalar las dependencias

```bash
python -m pip install -r requirements.txt
```

8. Ejecutar el dashboard con Streamlit

```bash
python -m streamlit run app.py
```

9. Abrir en el navegador

El dashboard se abrirá automáticamente en tu navegador. Si no ocurre, ingresa manualmente a:

```text
http://localhost:8501
```

*(Si es la primera vez que ejecutas Streamlit y solicita un correo electrónico en la terminal, presiona **Enter** para continuar. Para detener la aplicación, presiona `Ctrl + C` en la terminal).*


#### Opción B: Clonar con Git

```bash
git clone https://github.com/Javiergarzonmarquez/Tarea4-Calidad-del-Aire-en-Colombia_JavierGarz-n_Grupo_30.git
cd Tarea4-Calidad-del-Aire-en-Colombia_JavierGarz-n_Grupo_30
```

## Estructura del repositorio

```text
├── app.py                                                         # Código principal del dashboard en Streamlit
├── Calidad_del_Aire_en_Colombia_(Promedio_Anual)_20261020.csv     # Dataset del IDEAM
├── requirements.txt                                               # Dependencias de Python
├── Captura_Dashboard1.png                                         # Capturas de pantalla del dashboard
├── Captura_Dashboard2.png
├── Captura_Dashboard3.png
├── Captura_Dashboard4.png
├── Captura_Dashboard5.png
└── README.md                                                      # Documentación del proyecto
```

## Autor

* **Estudiante:** Javier Eduardo Garzón Márquez
* **Curso:** Programación para el análisis de datos (203008069) · Grupo 30
* **Universidad:** Universidad Nacional Abierta y a Distancia (UNAD)
* **Fecha:** Diciembre de 2026
