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
    "Variable": "Variable / Contaminante",
    "Unidades": "Unidades",
    "Promedio": "Concentración promedio",
    "Mediana": "Mediana",
    "Percentil 98": "Percentil 98",
    "Máximo": "Valor máximo",
    "Mínimo": "Valor mínimo",
    "No. de datos": "Número de datos",
    "Días de excedencias": "Días de excedencia",
}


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
    datos["Tipo de Estación"] = datos["Tipo de Estación"].fillna("Sin dato").astype(str)
    datos["Nombre del Departamento"] = datos["Nombre del Departamento"].fillna("Sin dato").astype(str)
    return datos


def miles(valor):
    """Formatea un número con punto de miles: 16727 -> '16.727'."""
    return f"{valor:,.0f}".replace(",", ".")


def dar_formato(ax, titulo, eje_x, eje_y):
    """Aplica un estilo visual uniforme a todos los gráficos."""
    ax.set_title(titulo, fontsize=12, loc="left")
    ax.set_xlabel(eje_x)
    ax.set_ylabel(eje_y)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.3)


df = cargar_datos()

# ---------------------------------------------------------------------------
# 1. Sidebar con filtros interactivos
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("Filtros")
    variables = st.multiselect(
        "Variable / Contaminante",
        options=sorted(df["Variable"].unique()),
        default=sorted(df["Variable"].unique()),
    )
    departamento = st.selectbox(
        "Departamento",
        options=["Todos"] + sorted(df["Nombre del Departamento"].unique()),
    )
    tipo_estacion = st.selectbox(
        "Tipo de estación",
        options=["Todos"] + sorted(df["Tipo de Estación"].unique()),
    )
    anio_min, anio_max = int(df["Año"].min()), int(df["Año"].max())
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
        f"Registros depurados sin duplicados ({anio_min}–{anio_max})."
    )

filtro = df["Variable"].isin(variables) & df["Año"].between(*rango_anio)
if departamento != "Todos":
    filtro &= df["Nombre del Departamento"] == departamento
if tipo_estacion != "Todos":
    filtro &= df["Tipo de Estación"] == tipo_estacion
dff = df[filtro]

# ---------------------------------------------------------------------------
# 2. Título descriptivo
# ---------------------------------------------------------------------------
st.title("Análisis de la Calidad del Aire en Colombia (Promedio Anual)")

texto_variables = (
    f"{len(variables)} seleccionadas"
    if len(variables) > 5
    else (", ".join(variables) or "ninguna")
)
st.caption(
    f"Mostrando {miles(len(dff))} de {miles(len(df))} registros · "
    f"Variables: {texto_variables} · "
    f"Departamento: {departamento} · "
    f"Estación: {tipo_estacion} · "
    f"Años: {rango_anio[0]} a {rango_anio[1]}"
)

if dff.empty:
    st.warning(
        "No hay registros con los filtros seleccionados. "
        "Amplíe el rango de años o seleccione más variables."
    )
    st.stop()

# ---------------------------------------------------------------------------
# 3a. Métricas clave (siempre visibles arriba)
# ---------------------------------------------------------------------------
c1, c2, c3, c4 = st.columns(4)
c1.metric("Registros", miles(len(dff)))

media_dff = dff["Promedio"].mean()
media_df = df["Promedio"].mean()
diff_media = media_dff - media_df

c2.metric(
    "Concentración media",
    f"{media_dff:.1f}".replace(".", ","),
    delta=(
        f"{'+' if diff_media >= 0 else '-'}"
        f"{abs(diff_media):.1f} frente al total".replace(".", ",")
        if len(dff) < len(df)
        else None
    ),
    delta_color="off",
)
c3.metric(
    "Desviación estándar",
    f"{dff['Promedio'].std():.1f}".replace(".", ",") if len(dff) > 1 else "—",
)
c4.metric(
    "Percentil 98 medio",
    f"{dff['Percentil 98'].mean():.1f}".replace(".", ",")
    if dff["Percentil 98"].notna().any()
    else "—",
)

tab_exp, tab_vis, tab_val, tab_hal = st.tabs(
    ["Exploración de datos", "Visualizaciones", "Validación estadística", "Hallazgos"]
)

# ---------------------------------------------------------------------------
# 3b. Exploración de datos
# ---------------------------------------------------------------------------
with tab_exp:
    st.subheader("Tabla de datos filtrados")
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
        height=300,
    )

    st.subheader("Resumen por variable")
    resumen = (
        dff.groupby("Variable")
        .agg(
            registros=("Promedio", "size"),
            promedio_medio=("Promedio", "mean"),
            promedio_desv=("Promedio", "std"),
            mediana=("Promedio", "median"),
            maximo_medio=("Máximo", "mean"),
        )
        .round(2)
        .sort_values("registros", ascending=False)
        .rename_axis("Variable")
        .rename(
            columns={
                "registros": "Registros",
                "promedio_medio": "Media",
                "promedio_desv": "Desv. estándar",
                "mediana": "Mediana",
                "maximo_medio": "Máximo medio",
            }
        )
    )
    st.dataframe(resumen, use_container_width=True)

# ---------------------------------------------------------------------------
# 4. Visualizaciones (gráficos de la Tarea 3 Parte 3, actualizados con dff)
# ---------------------------------------------------------------------------
with tab_vis:
    # Subconjunto PM10 (o variable más frecuente si PM10 no está seleccionada)
    if "PM10" in dff["Variable"].values:
        var_foco = "PM10"
    else:
        var_foco = dff["Variable"].value_counts().index[0]
    dff_foco = dff[dff["Variable"] == var_foco]

    col_a, col_b = st.columns(2)

    with col_a:
        fig, ax = plt.subplots(figsize=(6, 4))
        conteo = dff["Variable"].value_counts().head(10).sort_values()
        colores_barras = [COLORES.get(v, "#7A8792") for v in conteo.index]
        ax.barh(conteo.index, conteo.values, color=colores_barras)
        dar_formato(ax, "Variables con más registros (Top 10)", "Número de registros", "Variable")
        ax.grid(axis="x", alpha=0.3)
        ax.grid(axis="y", visible=False)
        st.pyplot(fig)
        st.caption("Cantidad de registros anuales disponibles por variable con los filtros actuales.")

    with col_b:
        fig, ax = plt.subplots(figsize=(6, 4))
        sns.boxplot(data=dff_foco, x="Promedio", color="#69b3a2", ax=ax, showfliers=True)
        dar_formato(
            ax,
            f"Distribución del promedio anual de {var_foco}",
            f"Promedio de {var_foco} (unidad reportada)",
            "",
        )
        st.pyplot(fig)
        st.caption("La línea central es la mediana; los puntos fuera de los bigotes representan valores inusualmente altos.")

    col_c, col_d = st.columns(2)

    with col_c:
        fig, ax = plt.subplots(figsize=(6, 4))
        scatter_df = dff_foco.dropna(subset=["Promedio", "Percentil 98"])
        if scatter_df.empty:
            st.info(f"No hay datos de Percentil 98 para {var_foco} con los filtros actuales.")
        else:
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
                f"Relación entre promedio y percentil 98 ({var_foco})",
                f"Promedio de {var_foco}",
                f"Percentil 98 de {var_foco}",
            )
            ax.legend(title="Tipo de estación", frameon=False)
            st.pyplot(fig)
            st.caption("Cada punto es un registro anual. A mayor promedio, suelen registrarse picos (percentil 98) más altos.")

    with col_d:
        fig, ax = plt.subplots(figsize=(6, 4))
        tendencia = (
            dff_foco.groupby("Año", as_index=False)["Promedio"]
            .mean()
            .sort_values("Año")
        )
        sns.lineplot(
            data=tendencia,
            x="Año",
            y="Promedio",
            marker="o",
            linewidth=2,
            color="#4c78a8",
            ax=ax,
        )
        dar_formato(
            ax,
            f"Evolución anual del promedio de {var_foco}",
            "Año",
            f"Promedio anual de {var_foco}",
        )
        ax.set_xticks(tendencia["Año"].tolist())
        ax.tick_params(axis="x", rotation=45)
        st.pyplot(fig)
        st.caption("Muestra cómo ha cambiado el promedio anual de la variable a lo largo del periodo filtrado.")

# ---------------------------------------------------------------------------
# 5. Validación estadística (Prueba t de Welch de la Tarea 3 Parte 1.8)
# ---------------------------------------------------------------------------
with tab_val:
    st.subheader(
        f"Comparación de {var_foco} entre las dos autoridades ambientales con más registros (prueba t de Welch)"
    )
    sub_prueba = dff_foco[["Autoridad Ambiental", "Promedio"]].dropna()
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
            st.success(
                f"Los registros de {var_foco} reportados por {g1_nombre} presentan un promedio "
                f"{abs(diferencia):.2f} unidades {'mayor' if diferencia > 0 else 'menor'} que los de {g2_nombre}. "
                "Esta diferencia es demasiado grande para atribuirla al azar."
            )
        else:
            st.info(
                f"Con los datos filtrados no podemos afirmar que {g1_nombre} y {g2_nombre} tengan promedios distintos "
                f"de {var_foco}: la diferencia observada ({abs(diferencia):.2f}) podría deberse al azar."
            )

        with st.expander("Detalle técnico"):
            st.markdown(
                f"""
- **Variable evaluada:** {var_foco}
- **H0:** los promedios de {g1_nombre} y {g2_nombre} son iguales.
- **H1:** los promedios de {g1_nombre} y {g2_nombre} son diferentes.
- {g1_nombre}: n = {miles(len(g1))}, media = {g1.mean():.2f} · {g2_nombre}: n = {miles(len(g2))}, media = {g2.mean():.2f}
- Prueba t de Welch (`scipy.stats.ttest_ind(..., equal_var=False)`): t = {t_stat:.2f}, p-value = {p_val:.2e}
- Con alpha = 0,05 **{'se rechaza' if p_val < 0.05 else 'no se rechaza'} H0**.
- *Nota:* la diferencia observada no demuestra causalidad; puede reflejar diferencias en ubicación de estaciones o cobertura de monitoreo.
"""
            )

# ---------------------------------------------------------------------------
# 6. Hallazgos (narrativa para audiencia no técnica, con el conjunto completo)
# ---------------------------------------------------------------------------
with tab_hal:
    st.caption(
        f"Los hallazgos se refieren al conjunto completo depurado ({miles(len(df))} registros), sin filtros."
    )
    texto, graficos = st.columns([3, 2])

    with texto:
        # NOTA: Revisa y ajusta esta narrativa con tus propias palabras (mín. 150 palabras).
        st.markdown(
            """
#### ¿Qué analicé?
Revisé los reportes anuales de calidad del aire en Colombia publicados por el IDEAM entre 2011 y 2025.
Después de retirar registros repetidos, el análisis reunió más de 16.700 mediciones tomadas por estaciones
ambientales fijas e indicativas en distintos departamentos del país. El enfoque principal estuvo puesto en
las partículas respirables conocidas como **PM10** (polvo fino presente en el aire), porque es el indicador
con mayor cantidad de información histórica disponible.

#### ¿Qué encontré?
- **Menos contaminación por PM10 en los últimos años:** entre 2011 y 2016 los niveles anuales se mantuvieron
  estables alrededor de 43 microgramos por metro cúbico, pero a partir de 2017 empezaron a bajar de forma
  constante hasta llegar a 26,7 en 2025.
- **Episodios locales muy elevados:** aunque la mayoría de las mediciones se ubican en rangos moderados
  (entre 20 y 50), cerca de 3 de cada 100 registros muestran concentraciones inusualmente altas, con casos
  que superan los 160.
- **Diferencias claras entre territorios:** las estaciones de la Secretaría Distrital de Ambiente (SDA, en Bogotá)
  registran niveles promedio de PM10 más altos que las de la CAR (39,4 frente a 34,7), una brecha demasiado
  amplia para explicarse por simple casualidad.
- **Cobertura concentrada en ciudades:** 9 de cada 10 mediciones provienen de estaciones fijas, agrupadas
  principalmente en grandes centros urbanos como Bogotá, Medellín y Cali.

#### ¿Qué significa?
A nivel general, el aire medido por PM10 ha mejorado durante la última década. Sin embargo, mirar solo el
promedio nacional puede ocultar alertas locales graves y diferencias importantes entre regiones. Además,
tener más registros en ciertas ciudades refleja dónde hay más equipos midiendo, no necesariamente que otras
zonas estén libres de contaminación.

#### ¿Qué se recomendaría?
1. **Revisar de forma prioritaria las estaciones con picos extremos** para identificar qué situaciones locales
   acompañan esos episodios y activar alertas tempranas.
2. **Evaluar las decisiones por territorio y por contaminante**, en lugar de depender de un único promedio nacional.
3. **Ampliar la red de monitoreo en departamentos con pocos registros**, de modo que las políticas públicas
   cuenten con información más equilibrada en todo el país.
"""
        )

    with graficos:
        pm10_total = df[df["Variable"] == "PM10"]

        fig, ax = plt.subplots(figsize=(5, 3.4))
        tend_total = pm10_total.groupby("Año", as_index=False)["Promedio"].mean().sort_values("Año")
        sns.lineplot(data=tend_total, x="Año", y="Promedio", marker="o", color="#F28D01", ax=ax)
        dar_formato(ax, "Evolución del promedio anual de PM10", "Año", "PM10 promedio (µg/m³)")
        ax.tick_params(axis="x", rotation=45)
        st.pyplot(fig)

        fig, ax = plt.subplots(figsize=(5, 3.4))
        conteo_est = df["Tipo de Estación"].value_counts()
        ax.bar(
            conteo_est.index,
            conteo_est.values,
            color=[COLORES_TIPO_ESTACION.get(t, "#7A8792") for t in conteo_est.index],
        )
        dar_formato(ax, "Registros según tipo de estación", "Tipo de estación", "Número de registros")
        st.pyplot(fig)

st.divider()
st.caption(
    "Tarea 4 · Programación para el análisis de datos · UNAD · "
    "Javier Eduardo Garzón Márquez · Grupo 30 · 2026"
)
plt.close("all")
