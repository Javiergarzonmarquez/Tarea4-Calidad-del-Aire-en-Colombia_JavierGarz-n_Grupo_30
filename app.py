"""Dashboard interactivo: Calidad del Aire en Colombia (Promedio Anual)."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st
from scipy import stats

# ---------------------------------------------------------------------------
# Configuración general
# ---------------------------------------------------------------------------
st.set_page_config(page_title="Calidad del Aire en Colombia · Dashboard", layout="wide")

RUTA_DATOS = Path(__file__).parent / "Calidad_del_Aire_en_Colombia_(Promedio_Anual)_20261020.csv"

COLORES = {
    "PM10": "#F28D01",
    "PM2.5": "#D9381E",
    "NO2": "#6950AC",
    "SO2": "#00A8B5",
    "O3": "#2E8B57",
    "CO": "#7A8792",
    "PST": "#0D6DA7",
    "NO": "#A65628",
}

COLORES_TIPO_ESTACION = {
    "Fija": "#0D6DA7",
    "Indicativa": "#F28D01",
    "Sin dato": "#7A8792",
}

ETIQUETAS = {
    "Año": "Año",
    "Autoridad Ambiental": "Autoridad ambiental",
    "Nombre del Departamento": "Departamento",
    "Nombre del Municipio": "Municipio",
    "Estación": "Estación de monitoreo",
    "Tipo de Estación": "Tipo de estación",
    "Variable": "Contaminante",
    "Unidades": "Unidades",
    "Promedio": "Concentración promedio",
    "Mediana": "Mediana",
    "Percentil 98": "Percentil 98",
    "Máximo": "Valor máximo",
    "Mínimo": "Valor mínimo",
    "No. de datos": "Número de datos",
    "Días de excedencias": "Días de excedencia",
}

# Palabras clave y unidades propias de variables meteorológicas (se excluyen de los KPIs)
PALABRAS_METEOROLOGICAS = (
    "temperatura",
    "humedad",
    "presión",
    "presion",
    "viento",
    "precipitación",
    "precipitacion",
    "radiación",
    "radiacion",
    "lluvia",
    "velocidad",
    "dirección",
    "direccion",
    "brillo",
    "evaporación",
    "evaporacion",
)

UNIDADES_METEOROLOGICAS = {
    "°c",
    "c",
    "grados",
    "°",
    "mmhg",
    "%",
    "mm",
    "m/s",
    "w/m2",
    "w/m²",
    "hpa",
}

MAPA_UNIDADES = {
    "ugm3": "µg/m³",
    "ug/m3": "µg/m³",
    "µg/m3": "µg/m³",
    "mgm3": "mg/m³",
    "mg/m3": "mg/m³",
}


def es_variable_meteorologica(nombre_var: str, unidad: str) -> bool:
    """Identifica variables meteorológicas por nombre o unidad para excluirlas de contaminantes."""
    nombre_low = str(nombre_var).strip().lower()
    unidad_low = str(unidad).strip().lower()
    if any(p in nombre_low for p in PALABRAS_METEOROLOGICAS):
        return True
    if unidad_low in UNIDADES_METEOROLOGICAS:
        return True
    return False


def formatear_unidad(serie_unidades: pd.Series) -> str:
    """Devuelve la unidad predominante en formato legible."""
    validas = serie_unidades.dropna().astype(str).str.strip()
    validas = validas[validas != ""]
    if validas.empty:
        return "unidades reportadas"
    moda = validas.mode().iloc[0]
    return MAPA_UNIDADES.get(moda.lower(), moda)


def miles(valor) -> str:
    """Formatea un número entero con punto de miles: 16727 -> '16.727'."""
    return f"{valor:,.0f}".replace(",", ".")


def decimal_es(valor: float, decimales: int = 1) -> str:
    """Formatea un número decimal con coma: 36.2 -> '36,2'."""
    return f"{valor:.{decimales}f}".replace(".", ",")


def dar_formato(ax, titulo, eje_x, eje_y):
    """Aplica un estilo visual uniforme a todos los gráficos."""
    ax.set_title(titulo, fontsize=11.5, fontweight="bold", loc="left", pad=10)
    ax.set_xlabel(eje_x)
    ax.set_ylabel(eje_y)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.3)


@st.cache_data
def cargar_datos() -> pd.DataFrame:
    """Lee el CSV, elimina duplicados y convierte columnas numéricas igual que en la Tarea 3."""
    datos = pd.read_csv(RUTA_DATOS)
    datos = datos.drop_duplicates().reset_index(drop=True)

    columnas_numericas = [
        "Año",
        "Promedio",
        "Suma",
        "No. de datos",
        "Mediana",
        "Percentil 98",
        "Máximo",
        "Mínimo",
        "Días de excedencias",
    ]
    for col in columnas_numericas:
        if col in datos.columns:
            serie = datos[col].astype("string").str.replace(",", "", regex=False).str.strip()
            datos[col] = pd.to_numeric(serie, errors="coerce")

    datos = datos.dropna(subset=["Año", "Variable", "Promedio"]).copy()
    datos["Año"] = datos["Año"].astype(int)
    datos["Variable"] = datos["Variable"].astype(str).str.strip()
    datos["Unidades"] = datos["Unidades"].fillna("").astype(str).str.strip()
    datos["Tipo de Estación"] = datos["Tipo de Estación"].fillna("Sin dato").astype(str).str.strip()
    datos["Nombre del Departamento"] = (
        datos["Nombre del Departamento"].fillna("Sin dato").astype(str).str.strip()
    )
    datos["Autoridad Ambiental"] = (
        datos["Autoridad Ambiental"].fillna("Sin dato").astype(str).str.strip()
    )
    return datos


df = cargar_datos()

# Separar contaminantes del aire de variables meteorológicas
unidades_por_var = df.groupby("Variable")["Unidades"].agg(formatear_unidad)
contaminantes_disponibles = sorted(
    [v for v, u in unidades_por_var.items() if not es_variable_meteorologica(v, u)]
)
if not contaminantes_disponibles:
    contaminantes_disponibles = sorted(df["Variable"].unique())

df_contaminantes = df[df["Variable"].isin(contaminantes_disponibles)].copy()

# ---------------------------------------------------------------------------
# 1. Sidebar con filtros interactivos (un contaminante a la vez, PM10 por defecto)
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("Filtros")
    indice_pm10 = (
        contaminantes_disponibles.index("PM10")
        if "PM10" in contaminantes_disponibles
        else 0
    )
    variable_sel = st.selectbox(
        "Contaminante (uno a la vez)",
        options=contaminantes_disponibles,
        index=indice_pm10,
        help="Se muestran únicamente contaminantes del aire para evitar mezclar unidades distintas.",
    )
    departamento = st.selectbox(
        "Departamento",
        options=["Todos"] + sorted(df_contaminantes["Nombre del Departamento"].unique()),
    )
    tipo_estacion = st.selectbox(
        "Tipo de estación",
        options=["Todos"] + sorted(df_contaminantes["Tipo de Estación"].unique()),
    )
    anio_min, anio_max = int(df_contaminantes["Año"].min()), int(df_contaminantes["Año"].max())
    rango_anio = st.slider(
        "Año",
        min_value=anio_min,
        max_value=anio_max,
        value=(anio_min, anio_max),
        step=1,
    )
    st.divider()
    st.caption(
        "Datos: Calidad del Aire en Colombia (Promedio Anual) · IDEAM. "
        f"Base depurada sin duplicados ({anio_min}–{anio_max}). "
        "Las variables meteorológicas se excluyen de los indicadores de concentración."
    )

# Base del contaminante seleccionado (para referencia histórica del mismo contaminante)
df_var = df_contaminantes[df_contaminantes["Variable"] == variable_sel]

filtro = (df_contaminantes["Variable"] == variable_sel) & df_contaminantes["Año"].between(
    *rango_anio
)
if departamento != "Todos":
    filtro &= df_contaminantes["Nombre del Departamento"] == departamento
if tipo_estacion != "Todos":
    filtro &= df_contaminantes["Tipo de Estación"] == tipo_estacion

dff = df_contaminantes[filtro].copy()

# Base sin filtro de contaminante para el gráfico de apoyo de frecuencias por contaminante
filtro_general = df_contaminantes["Año"].between(*rango_anio)
if departamento != "Todos":
    filtro_general &= df_contaminantes["Nombre del Departamento"] == departamento
if tipo_estacion != "Todos":
    filtro_general &= df_contaminantes["Tipo de Estación"] == tipo_estacion
dff_contaminantes = df_contaminantes[filtro_general]

# ---------------------------------------------------------------------------
# 2. Título descriptivo
# ---------------------------------------------------------------------------
st.title("Análisis de la Calidad del Aire en Colombia (Promedio Anual)")

if dff.empty:
    st.warning(
        f"No hay registros de {variable_sel} con los filtros seleccionados. "
        "Amplíe el rango de años o cambie el departamento / tipo de estación."
    )
    st.stop()

unidad_sel = formatear_unidad(dff["Unidades"])
color_sel = COLORES.get(variable_sel, "#0D6DA7")

st.caption(
    f"Contaminante activo: **{variable_sel} ({unidad_sel})** · "
    f"Mostrando {miles(len(dff))} de {miles(len(df_var))} registros de {variable_sel} · "
    f"Departamento: {departamento} · "
    f"Estación: {tipo_estacion} · "
    f"Años: {rango_anio[0]} a {rango_anio[1]}"
)

# ---------------------------------------------------------------------------
# 3a. Métricas clave (siempre con un único contaminante y su unidad)
# ---------------------------------------------------------------------------
c1, c2, c3, c4 = st.columns(4)
c1.metric(f"Registros de {variable_sel}", miles(len(dff)))

media_dff = dff["Promedio"].mean()
media_var = df_var["Promedio"].mean()
diff_media = media_dff - media_var

c2.metric(
    f"Concentración media ({unidad_sel})",
    f"{decimal_es(media_dff)} {unidad_sel}",
    delta=(
        f"{'+' if diff_media >= 0 else '-'}"
        f"{decimal_es(abs(diff_media))} {unidad_sel} vs. histórico de {variable_sel}"
        if len(dff) < len(df_var)
        else None
    ),
    delta_color="off",
)
c3.metric(
    f"Desviación estándar ({unidad_sel})",
    f"{decimal_es(dff['Promedio'].std())} {unidad_sel}" if len(dff) > 1 else "—",
)
c4.metric(
    f"Percentil 98 medio ({unidad_sel})",
    f"{decimal_es(dff['Percentil 98'].mean())} {unidad_sel}"
    if dff["Percentil 98"].notna().any()
    else "—",
)

# Pestañas: gráficos esenciales al frente, seguidos de hallazgos, validación y exploración
tab_vis, tab_hal, tab_val, tab_exp = st.tabs(
    ["Visualizaciones", "Hallazgos", "Validación estadística", "Exploración de datos"]
)

# ---------------------------------------------------------------------------
# 4. Visualizaciones (Gráficos esenciales al frente + bloque de apoyo)
# ---------------------------------------------------------------------------
with tab_vis:
    st.subheader(f"Gráficos esenciales · {variable_sel} ({unidad_sel})")

    # --- Gráfico esencial 1: Evolución anual + advertencia de cobertura ---
    tendencia = (
        dff.groupby("Año", as_index=False)
        .agg(Promedio=("Promedio", "mean"), Registros=("Promedio", "size"))
        .sort_values("Año")
    )

    fig, ax = plt.subplots(figsize=(10, 3.8))
    sns.lineplot(
        data=tendencia,
        x="Año",
        y="Promedio",
        marker="o",
        linewidth=2.3,
        color=color_sel,
        ax=ax,
    )
    if len(tendencia) >= 1:
        primero = tendencia.iloc[0]
        ultimo = tendencia.iloc[-1]
        ax.annotate(
            f"{decimal_es(primero['Promedio'])}",
            (primero["Año"], primero["Promedio"]),
            textcoords="offset points",
            xytext=(0, 8),
            ha="center",
            fontsize=9,
            fontweight="bold",
        )
        if len(tendencia) > 1:
            ax.annotate(
                f"{decimal_es(ultimo['Promedio'])}",
                (ultimo["Año"], ultimo["Promedio"]),
                textcoords="offset points",
                xytext=(0, 8),
                ha="center",
                fontsize=9,
                fontweight="bold",
            )

    dar_formato(
        ax,
        f"1. Evolución anual del promedio de {variable_sel}",
        "Año",
        f"Promedio anual de {variable_sel} ({unidad_sel})",
    )
    ax.set_xticks(tendencia["Año"].tolist())
    ax.tick_params(axis="x", rotation=45)
    ax.set_ylim(0, tendencia["Promedio"].max() * 1.18)
    st.pyplot(fig)
    plt.close(fig)

    anio_ini = int(tendencia.iloc[0]["Año"])
    anio_fin = int(tendencia.iloc[-1]["Año"])
    val_ini = tendencia.iloc[0]["Promedio"]
    val_fin = tendencia.iloc[-1]["Promedio"]
    reg_ini = int(tendencia.iloc[0]["Registros"])
    reg_fin = int(tendencia.iloc[-1]["Registros"])

    if variable_sel == "PM10" and departamento == "Todos" and tipo_estacion == "Todos" and anio_ini == 2011 and anio_fin == 2025:
        st.caption(
            f"**Conclusión:** el promedio anual de PM10 se mantuvo cerca de 43 {unidad_sel} entre 2011 y 2016, "
            f"y descendió progresivamente hasta {decimal_es(val_fin)} {unidad_sel} en 2025."
        )
    else:
        st.caption(
            f"**Conclusión:** en el periodo {anio_ini}–{anio_fin}, el promedio anual de {variable_sel} "
            f"pasó de {decimal_es(val_ini)} a {decimal_es(val_fin)} {unidad_sel}."
        )

    st.info(
        f"**Advertencia de cobertura:** el número de registros de {variable_sel} pasó de "
        f"**{miles(reg_ini)}** en {anio_ini} a **{miles(reg_fin)}** en {anio_fin}. "
        "Al cambiar el tamaño y la distribución de la red de monitoreo a lo largo del tiempo, "
        "la reducción en el promedio no debe leerse como una mejora definitiva ni uniforme en todo el país."
    )

    # --- Gráficos esenciales 2 y 3 lado a lado ---
    col_aa, col_est = st.columns(2)

    with col_aa:
        aa_resumen = (
            dff.groupby("Autoridad Ambiental", as_index=False)
            .agg(Promedio=("Promedio", "mean"), Registros=("Promedio", "size"))
        )
        # Se muestran las 6 autoridades con más registros (mínimo 2 registros si existen)
        aa_filtradas = aa_resumen[aa_resumen["Registros"] >= 2]
        if aa_filtradas.empty:
            aa_filtradas = aa_resumen
        top_aa = aa_filtradas.sort_values("Registros", ascending=False).head(6)
        top_aa = top_aa.sort_values("Promedio", ascending=True)
        top2_nombres = set(
            aa_filtradas.sort_values("Registros", ascending=False).head(2)["Autoridad Ambiental"]
        )

        fig, ax = plt.subplots(figsize=(6.2, 4.2))
        colores_aa = [
            color_sel if aa in top2_nombres else "#9AA5B1"
            for aa in top_aa["Autoridad Ambiental"]
        ]
        barras = ax.barh(top_aa["Autoridad Ambiental"], top_aa["Promedio"], color=colores_aa)
        for barra, n_reg in zip(barras, top_aa["Registros"]):
            ancho = barra.get_width()
            ax.text(
                ancho + (top_aa["Promedio"].max() * 0.02),
                barra.get_y() + barra.get_height() / 2,
                f"{decimal_es(ancho)} (n={miles(n_reg)})",
                va="center",
                fontsize=8.5,
            )
        dar_formato(
            ax,
            f"2. Comparación entre autoridades ambientales ({variable_sel})",
            f"Promedio de {variable_sel} ({unidad_sel})",
            "",
        )
        ax.set_xlim(0, top_aa["Promedio"].max() * 1.32)
        ax.grid(axis="x", alpha=0.3)
        ax.grid(axis="y", visible=False)
        st.pyplot(fig)
        plt.close(fig)

        if len(top_aa) >= 2:
            mayor_aa = top_aa.iloc[-1]
            menor_aa = top_aa.iloc[0]
            st.caption(
                f"**Conclusión:** entre las autoridades con mayor volumen de datos (resaltadas las dos principales), "
                f"{mayor_aa['Autoridad Ambiental']} registra el promedio más alto ({decimal_es(mayor_aa['Promedio'])} {unidad_sel}) "
                f"frente a {menor_aa['Autoridad Ambiental']} ({decimal_es(menor_aa['Promedio'])} {unidad_sel})."
            )
        else:
            st.caption("Solo hay una autoridad ambiental disponible con los filtros actuales.")

    with col_est:
        conteo_est = dff["Tipo de Estación"].value_counts()
        total_est = conteo_est.sum()

        fig, ax = plt.subplots(figsize=(6.2, 4.2))
        colores_est = [COLORES_TIPO_ESTACION.get(t, "#7A8792") for t in conteo_est.index]
        barras_est = ax.bar(conteo_est.index, conteo_est.values, color=colores_est)
        for barra in barras_est:
            alto = barra.get_height()
            pct = 100 * alto / total_est
            ax.text(
                barra.get_x() + barra.get_width() / 2,
                alto + (conteo_est.max() * 0.02),
                f"{miles(alto)} ({decimal_es(pct)}%)",
                ha="center",
                fontsize=9,
            )
        dar_formato(
            ax,
            f"3. Registros por tipo de estación ({variable_sel})",
            "Tipo de estación",
            "Número de registros",
        )
        ax.set_ylim(0, conteo_est.max() * 1.18)
        st.pyplot(fig)
        plt.close(fig)

        est_dom = conteo_est.index[0]
        pct_dom = 100 * conteo_est.iloc[0] / total_est
        st.caption(
            f"**Conclusión:** el monitoreo de {variable_sel} se concentra en estaciones de tipo **{est_dom}** "
            f"({decimal_es(pct_dom)}% de los registros), ubicadas principalmente en centros urbanos."
        )

    # --- Gráficos de apoyo (secundarios) ---
    st.divider()
    with st.expander("Gráficos de apoyo (distribución, picos extremos y cobertura por contaminante)", expanded=False):
        col_ap1, col_ap2 = st.columns(2)

        with col_ap1:
            fig, ax = plt.subplots(figsize=(6, 3.8))
            sns.boxplot(data=dff, x="Promedio", color="#69b3a2", ax=ax, showfliers=True)
            dar_formato(
                ax,
                f"Distribución del promedio anual de {variable_sel}",
                f"Promedio de {variable_sel} ({unidad_sel})",
                "",
            )
            st.pyplot(fig)
            plt.close(fig)
            st.caption(
                "La línea central marca la mediana; los puntos fuera de los bigotes señalan episodios inusualmente altos."
            )

        with col_ap2:
            scatter_df = dff.dropna(subset=["Promedio", "Percentil 98"])
            if scatter_df.empty:
                st.info(f"No hay datos de Percentil 98 para {variable_sel} con los filtros actuales.")
            else:
                fig, ax = plt.subplots(figsize=(6, 3.8))
                sns.scatterplot(
                    data=scatter_df,
                    x="Promedio",
                    y="Percentil 98",
                    hue="Tipo de Estación",
                    palette=COLORES_TIPO_ESTACION,
                    alpha=0.65,
                    ax=ax,
                )
                dar_formato(
                    ax,
                    f"Relación entre promedio y percentil 98 ({variable_sel})",
                    f"Promedio de {variable_sel} ({unidad_sel})",
                    f"Percentil 98 ({unidad_sel})",
                )
                ax.legend(title="Tipo de estación", frameon=False)
                st.pyplot(fig)
                plt.close(fig)
                st.caption(
                    "Cada punto es un registro anual. A mayor promedio anual, suelen presentarse picos (percentil 98) más elevados."
                )

        fig, ax = plt.subplots(figsize=(9, 3.6))
        conteo_var = dff_contaminantes["Variable"].value_counts().head(10).sort_values()
        colores_var = [COLORES.get(v, "#7A8792") for v in conteo_var.index]
        ax.barh(conteo_var.index, conteo_var.values, color=colores_var)
        dar_formato(
            ax,
            "Contaminantes con más registros en la red (Top 10)",
            "Número de registros",
            "Contaminante",
        )
        ax.grid(axis="x", alpha=0.3)
        ax.grid(axis="y", visible=False)
        st.pyplot(fig)
        plt.close(fig)
        st.caption(
            "Disponibilidad de registros por contaminante (excluyendo variables meteorológicas) según departamento, estación y años activos."
        )

# ---------------------------------------------------------------------------
# 5. Hallazgos (Componente 2: narrativa para audiencia no técnica)
# ---------------------------------------------------------------------------
with tab_hal:
    st.caption(
        f"Estos hallazgos resumen el conjunto completo depurado ({miles(len(df))} registros), sin filtros activos."
    )
    texto, graficos = st.columns([3, 2])

    with texto:
        # NOTA: Revisa y ajusta esta narrativa con tus propias palabras (mín. 150 palabras).
        st.markdown(
            """
#### ¿Qué analicé?
Revisé los reportes anuales de calidad del aire en Colombia publicados por el IDEAM entre 2011 y 2025.
Después de retirar registros repetidos, el análisis reunió más de 16.700 mediciones tomadas por estaciones
ambientales fijas e indicativas en distintos departamentos del país. Para evitar mezclar unidades distintas,
el foco principal estuvo puesto en las partículas respirables **PM10** (polvo fino presente en el aire, medido
en microgramos por metro cúbico), que es el contaminante con mayor volumen de información histórica.

#### ¿Qué encontré?
- **Menos contaminación promedio por PM10 en los últimos años, pero con más estaciones midiendo:** entre
  2011 y 2016 el promedio anual se mantuvo alrededor de 43 µg/m³ y desde 2017 descendió hasta 26,7 µg/m³
  en 2025. Sin embargo, en ese mismo lapso la cobertura de PM10 creció de **143 registros en 2011 a 293 en 2025**,
  por lo que esta caída no debe leerse todavía como definitiva ni uniforme en todo el territorio.
- **Episodios locales muy elevados:** aunque la mayoría de las mediciones se ubican entre 20 y 50 µg/m³,
  cerca de 3 de cada 100 registros presentan concentraciones inusualmente altas, con casos que superan los 160 µg/m³.
- **Diferencias claras entre autoridades ambientales:** las estaciones de la Secretaría Distrital de Ambiente
  (SDA, en Bogotá) registran niveles promedio de PM10 más altos que las de la CAR (39,4 frente a 34,7 µg/m³),
  una brecha demasiado amplia para atribuirse al azar.
- **Cobertura concentrada en estaciones fijas y grandes ciudades:** 9 de cada 10 mediciones provienen de
  estaciones fijas, concentradas principalmente en Bogotá, Medellín y Cali.

#### ¿Qué significa?
A primera vista, el aire medido por PM10 muestra una tendencia favorable en la última década, pero el cambio
en el número de estaciones monitoreadas impide concluir que la mejora sea definitiva en todo el país.
Además, depender únicamente del promedio nacional oculta picos locales críticos y diferencias reales entre
regiones.

#### ¿Qué se recomendaría?
1. **Revisar de forma prioritaria las estaciones con picos extremos** para identificar qué situaciones locales
   acompañan esos episodios y activar alertas tempranas.
2. **Evaluar las decisiones por territorio y por contaminante individual**, sin mezclar indicadores con
   unidades diferentes.
3. **Ampliar y estabilizar la red de monitoreo en departamentos con pocos registros**, para comparar tendencias
   a lo largo del tiempo sobre una base territorial más homogénea.
"""
        )

    with graficos:
        pm10_total = df[df["Variable"] == "PM10"]

        fig, ax = plt.subplots(figsize=(5.5, 3.5))
        tend_total = pm10_total.groupby("Año", as_index=False)["Promedio"].mean().sort_values("Año")
        sns.lineplot(
            data=tend_total, x="Año", y="Promedio", marker="o", linewidth=2.2, color="#F28D01", ax=ax
        )
        dar_formato(
            ax,
            "Evolución del polvo fino en el aire (PM10)",
            "Año del reporte",
            "Nivel promedio (µg/m³)",
        )
        ax.set_xticks(tend_total["Año"].tolist())
        ax.tick_params(axis="x", rotation=45)
        st.pyplot(fig)
        plt.close(fig)
        st.caption(
            "El promedio anual bajó de ~43 a 26,7 µg/m³, mientras la red pasó de 143 a 293 registros anuales."
        )

        fig, ax = plt.subplots(figsize=(5.5, 3.5))
        top2_aa = pm10_total["Autoridad Ambiental"].value_counts().head(2).index
        comp_aa = (
            pm10_total[pm10_total["Autoridad Ambiental"].isin(top2_aa)]
            .groupby("Autoridad Ambiental")["Promedio"]
            .mean()
            .sort_values()
        )
        barras = ax.barh(comp_aa.index, comp_aa.values, color=["#00A8B5", "#D9381E"])
        for barra in barras:
            ancho = barra.get_width()
            ax.text(
                ancho + 0.8,
                barra.get_y() + barra.get_height() / 2,
                f"{decimal_es(ancho)} µg/m³",
                va="center",
            )
        dar_formato(
            ax,
            "Nivel promedio de PM10 en las dos redes con más datos",
            "Nivel promedio en el aire (µg/m³)",
            "",
        )
        ax.set_xlim(0, comp_aa.max() * 1.25)
        ax.grid(axis="x", alpha=0.3)
        ax.grid(axis="y", visible=False)
        st.pyplot(fig)
        plt.close(fig)
        st.caption(
            "Las estaciones de la SDA reportan concentraciones promedio más altas de PM10 que las de la CAR."
        )

# ---------------------------------------------------------------------------
# 6. Validación estadística (Prueba t de Welch de la Tarea 3 Parte 1.8)
# ---------------------------------------------------------------------------
with tab_val:
    st.subheader(
        f"Comparación de {variable_sel} ({unidad_sel}) entre las dos autoridades ambientales con más registros"
    )
    sub_prueba = dff[["Autoridad Ambiental", "Promedio"]].dropna()
    conteos_aa = sub_prueba["Autoridad Ambiental"].value_counts()
    grupos_validos = conteos_aa[conteos_aa >= 2].index.tolist()[:2]

    if len(grupos_validos) < 2:
        st.info(
            "Con los filtros actuales no hay al menos dos autoridades ambientales con suficientes registros para comparar."
        )
    else:
        g1_nombre, g2_nombre = grupos_validos
        g1 = sub_prueba.loc[sub_prueba["Autoridad Ambiental"] == g1_nombre, "Promedio"]
        g2 = sub_prueba.loc[sub_prueba["Autoridad Ambiental"] == g2_nombre, "Promedio"]
        t_stat, p_val = stats.ttest_ind(g1, g2, equal_var=False)
        diferencia = g1.mean() - g2.mean()

        if p_val < 0.05:
            if variable_sel == "PM10" and {g1_nombre, g2_nombre} == {"SDA", "CAR"}:
                media_sda = g1.mean() if g1_nombre == "SDA" else g2.mean()
                media_car = g1.mean() if g1_nombre == "CAR" else g2.mean()
                diff_sda_car = abs(media_sda - media_car)
                st.success(
                    f"Las estaciones de la Secretaría Distrital de Ambiente (SDA, en Bogotá) registran un promedio de "
                    f"{decimal_es(media_sda, 1)} µg/m³ (microgramos por metro cúbico) de polvo fino PM10, frente a "
                    f"{decimal_es(media_car, 1)} µg/m³ en las estaciones de la CAR (Corporación Autónoma Regional de "
                    f"Cundinamarca). Esta diferencia de {decimal_es(diff_sda_car, 1)} µg/m³ es demasiado amplia para "
                    f"explicarse por azar."
                )
            else:
                st.success(
                    f"Los registros de {variable_sel} reportados por {g1_nombre} presentan un promedio "
                    f"{decimal_es(abs(diferencia), 2)} {unidad_sel} {'mayor' if diferencia > 0 else 'menor'} "
                    f"que los de {g2_nombre}. Esta diferencia es demasiado grande para atribuirla al azar."
                )
        else:
            st.info(
                f"Con los datos filtrados no podemos afirmar que {g1_nombre} y {g2_nombre} tengan promedios distintos "
                f"de {variable_sel}: la diferencia observada ({decimal_es(abs(diferencia), 2)} {unidad_sel}) podría deberse al azar."
            )

        with st.expander("Detalle técnico"):
            st.markdown(
                f"""
- **Contaminante evaluado:** {variable_sel} ({unidad_sel})
- **H0:** los promedios de {g1_nombre} y {g2_nombre} son iguales.
- **H1:** los promedios de {g1_nombre} y {g2_nombre} son diferentes.
- {g1_nombre}: n = {miles(len(g1))}, media = {decimal_es(g1.mean(), 2)} {unidad_sel} · {g2_nombre}: n = {miles(len(g2))}, media = {decimal_es(g2.mean(), 2)} {unidad_sel}
- Prueba t de Welch (`scipy.stats.ttest_ind(..., equal_var=False)`): t = {decimal_es(t_stat, 2)}, p-value = {p_val:.2e}
- Con alpha = 0,05 **{'se rechaza' if p_val < 0.05 else 'no se rechaza'} H0**.
- *Nota:* la diferencia observada no demuestra causalidad; puede reflejar diferencias en ubicación de estaciones o cobertura de monitoreo.
"""
            )
            
# ---------------------------------------------------------------------------
# 7. Exploración de datos
# ---------------------------------------------------------------------------
with tab_exp:
    st.subheader(f"Tabla de datos filtrados · {variable_sel} ({unidad_sel})")
    columnas_visibles = [
        "Año",
        "Autoridad Ambiental",
        "Nombre del Departamento",
        "Nombre del Municipio",
        "Estación",
        "Tipo de Estación",
        "Variable",
        "Unidades",
        "Promedio",
        "Percentil 98",
        "Máximo",
    ]
    st.dataframe(
        dff[columnas_visibles].rename(columns=ETIQUETAS),
        use_container_width=True,
        hide_index=True,
        height=320,
    )

    st.subheader(f"Resumen por autoridad ambiental ({variable_sel} · {unidad_sel})")
    resumen_aa = (
        dff.groupby("Autoridad Ambiental")
        .agg(
            registros=("Promedio", "size"),
            promedio_medio=("Promedio", "mean"),
            promedio_desv=("Promedio", "std"),
            mediana=("Promedio", "median"),
            maximo_medio=("Máximo", "mean"),
        )
        .round(2)
        .sort_values("registros", ascending=False)
        .rename_axis("Autoridad ambiental")
        .rename(
            columns={
                "registros": "Registros",
                "promedio_medio": f"Media ({unidad_sel})",
                "promedio_desv": f"Desv. estándar ({unidad_sel})",
                "mediana": f"Mediana ({unidad_sel})",
                "maximo_medio": f"Máximo medio ({unidad_sel})",
            }
        )
    )
    st.dataframe(resumen_aa, use_container_width=True)

st.divider()
st.caption(
    "Tarea 4 · Programación para el análisis de datos · UNAD · "
    "Javier Eduardo Garzón Márquez · Grupo 30 · 2026"
)
