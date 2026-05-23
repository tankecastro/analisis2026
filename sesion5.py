import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
import streamlit as st
import io

st.set_page_config(
    page_title="Clase # 5 de Análisis de datos",
    layout="wide"
)

def cargar_datos():
    df = pd.read_csv("Dataset_Airbnb_v2.csv", encoding='UTF8')
    #df = pd.read_csv(r"C:\Analisis\Dataset_Airbnb_v2.csv", encoding='UTF8')
    df.columns = ["ID","Nombre","Ciudad","Tipo_propiedad","Precio",
                "Num_huespedes","Num_habitaciones","Num_banos",
                "Puntuacion","Num_comentarios","Disponibilidad",
                "Superhost","Fecha"]
    # Imputar Precio con mediana por Ciudad
    df["Precio"] = df.groupby("Ciudad")["Precio"].transform(
        lambda x: x.fillna(x.median())
    )
    # Imputar Puntuacion con mediana por Tipo_propiedad
    df["Puntuacion"] = df.groupby("Tipo_propiedad")["Puntuacion"].transform(
        lambda x: x.fillna(x.median())
    )
    # Imputar Num_comentarios con mediana global
    df["Num_comentarios"] = df["Num_comentarios"].fillna(
        df["Num_comentarios"].median()
    )
    return df

df = cargar_datos()

#h1
st.title("Airbnb Colombia - Clase de Análisis")
st.header("Etiqueta h2")
st.subheader("Etiqueta h3")

st.write("Texto genérico y standar que utilizamos")
st.markdown("**Negrillla** - *cursiva*")
st.markdown("""
- **6.000** Alojamientos
- **6** Ciudades de Colombia
- Precio promedio de mas de *200 USD*
""")

st.divider()

st.success("Evento exitoso")
st.warning("Advertencias!")
st.error("Mostrar un error informativo")
st.info("Muestro información genérica")
st.code("df.groupby('Ciudad')['Precio']", language="python")

ciudad_sel = st.sidebar.selectbox(
    "Ciudad",
    options=["Todas"] + df["Ciudad"].unique().tolist()
)

tipos_sel = st.sidebar.multiselect(
    "Tipo de propiedad",
    options=df["Tipo_propiedad"].unique().tolist(),
    default=df["Tipo_propiedad"].unique().tolist()
)

dff = df.copy()
if ciudad_sel != "Todas":
    dff = dff[dff["Ciudad"] == ciudad_sel]
if tipos_sel:
    dff = dff[dff["Tipo_propiedad"].isin(tipos_sel)]

st.write("Mostrando", len(dff), "Alojamientos")

rango_precio = st.sidebar.slider(
    "Rango en dólares",
    min_value = 10,
    max_value = 500,
    value = (10, 500)
)

superhost = st.sidebar.radio(
    "Superhost",
    options=["Todos", "Solo los super", "Solo No"]
)

puntuacion_max = st.sidebar.slider(
    "Puntuación del Alojamiento",
    min_value=1.0,
    max_value=5.0,
    value = 4.9,
    step = 0.1
)

mostrar_tabla = st.sidebar.checkbox("Mostrar tabla?", value=True)
#"Todos", "Solo los super", "Solo No"
if superhost == "Solo los super": dff = dff[dff["Superhost"] == "Sí"]
if superhost == "Solo No": dff = dff[dff["Superhost"] == "No"]

dff = dff[
    dff["Precio"].between(rango_precio[0], rango_precio[1]) &
    (dff["Puntuacion"] <= puntuacion_max)
]

st.write("Mostrando", len(dff), "Alojamientos")

c1,c2,c3= st.columns(3)

c1.metric(
    label = "Total ",
    value = str(len(dff)) + "Alojamientos"
)

c2.metric(
    label = "Precio Promedio",
    value = "USD " + str(round(dff["Precio"].mean(),1)),
    delta = "10 USD vs 2025"
)

c3.metric(
    label = "Puntuacion Promedio",
    value = str(round(dff["Puntuacion"].mean(),1))
)

st.divider()
if mostrar_tabla:
    st.dataframe(dff.head(20), use_container_width=True)
col1,col2= st.columns(2)

with col1:
    st.subheader("Precio promedio por ciudad")
    if len(dff) > 0:
        orden = (dff.groupby("Ciudad")["Precio"]
                    .mean().sort_values(ascending=False).index)
        fig, ax = plt.subplots(figsize=(6, 4))
        sns.barplot(data=dff, x="Ciudad", y="Precio",
                    order=orden, palette="Blues_r",
                    estimator="mean", errorbar=None, ax=ax)
        ax.set_xlabel("Ciudad")
        ax.set_ylabel("Precio (USD)")
        ax.tick_params(axis="x", rotation=20)
        ax.grid(axis="y", alpha=0.3)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close()

with col2:
    st.subheader("Boxplot por tipo")
    orden_t = (dff.groupby("Tipo_propiedad")["Precio"]
                  .median()
                  .sort_values(ascending=False)
                  .index.tolist())
    fig2, ax2 = plt.subplots(figsize=(6, 4))
    sns.boxplot(data=dff, x="Tipo_propiedad", y="Precio",
                order=orden_t, palette="Set3", ax=ax2)
    ax2.tick_params(axis="x", rotation=15)
    plt.tight_layout()
    st.pyplot(fig2)
    plt.close(fig2)

col3,col4= st.columns(2)

with col3:
    st.subheader("Mapa de correlacion")
    cols_num = ["Precio","Num_habitaciones",
                "Num_huespedes","Puntuacion","Disponibilidad"]
    corr = dff[cols_num].corr().round(2)
    fig3, ax3 = plt.subplots(figsize=(6, 5))
    sns.heatmap(corr, annot=True, fmt=".2f",
                cmap="coolwarm", center=0,
                square=True, linewidths=0.5, ax=ax3)
    plt.tight_layout()
    st.pyplot(fig3)
    plt.close(fig3)

with col4:
    st.subheader("Mapa de calor")
    tabla = pd.pivot_table(
        dff, index="Ciudad",
        columns="Tipo_propiedad",
        values="Precio", aggfunc="mean"
    ).round(0)
    fig4, ax4 = plt.subplots(figsize=(6, 5))
    sns.heatmap(tabla, annot=True, fmt=".0f",
                cmap="YlOrRd", linewidths=0.5, ax=ax4)
    ax4.tick_params(axis="x", rotation=20)
    plt.tight_layout()
    st.pyplot(fig4)
    plt.close(fig4)

st.divider()

st.dataframe(dff, width='stretch')

st.subheader("Resumen por Ciudad")

resumen = dff.groupby("Ciudad").agg(
    Alojamientos = ("ID", "count"),
    Precio_medio = ("Precio",  "mean"),
    Mediana = ("Precio", "median"),
    Puntuacion_media = ("Puntuacion", "mean")
)
st.dataframe(resumen, width='stretch')

st.divider()

csv = dff.to_csv(index=False).encode("utf-8")
st.download_button(
    label = "Descargar datos filtrados",
    data = csv,
    file_name = "datos_filtrados.csv",
    mime = "text/csv"
)

buffer = io.BytesIO()
with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
    dff.to_excel(writer,
        sheet_name = "Datos filtrados",
        index=False)
    resumen.to_excel(writer, sheet_name = "Resumen")
st.download_button(
    label = "Descargar datos filtrados en version excel",
    data = buffer.getvalue(),
    file_name = "Excel.xlsx",
    mime = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)