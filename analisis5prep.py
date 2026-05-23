import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import io

# Configuracion de pagina — primera linea despues de imports
st.set_page_config(
    page_title="Airbnb Colombia",
    page_icon="casa",
    layout="wide"
)

# Carga con cache — no relee el CSV en cada clic
@st.cache_data
def cargar_datos():
    df = pd.read_csv("datasets/Dataset_Airbnb_v2.csv", encoding="utf8")
    df.columns = ["ID","Nombre","Ciudad","Tipo_propiedad","Precio",
                  "Num_huespedes","Num_habitaciones","Num_banos",
                  "Puntuacion","Num_comentarios","Disponibilidad",
                  "Superhost","Fecha"]
    df["Precio"] = df.groupby("Ciudad")["Precio"].transform(
        lambda x: x.fillna(x.median()))
    df["Puntuacion"] = df.groupby("Tipo_propiedad")["Puntuacion"].transform(
        lambda x: x.fillna(x.median()))
    df["Num_comentarios"] = df["Num_comentarios"].fillna(
        df["Num_comentarios"].median())
    return df

df = cargar_datos()   # 6,000 filas — listo para graficar
st.title("Airbnb Colombia — Analisis de listings")

# Jerarquia de titulos
st.title("Titulo principal H1")
st.header("Seccion H2")
st.subheader("Subseccion H3")

# Texto y markdown
st.write("Texto simple o cualquier objeto Python")
st.markdown("**Negrita**, *cursiva*, codigo entre backticks")
st.markdown("""
### Resumen del dataset
- **6,000** listings en Colombia
- **5** ciudades: Bogota, Medellin, Cali, Cartagena, Santa Marta
- Precio promedio: **USD 242.6** por noche
- Puntuacion media: **4.38**
""")

# Separadores
st.divider()

# Alertas
st.success("Datos cargados: 6,000 filas, 0 nulos")
st.warning("Revisa los valores nulos antes de graficar")
st.error("Archivo CSV no encontrado")
st.info("Usa @st.cache_data para acelerar la app")

# Codigo formateado en pantalla
st.code("df.groupby('Ciudad')['Precio'].mean()", language="python")

st.sidebar.header("Filtros")

# selectbox: una sola opcion — devuelve string
ciudad_sel = st.sidebar.selectbox(
    "Ciudad",
    options=["Todas"] + df["Ciudad"].unique().tolist()
    # Todas · Bogota · Medellin · Cali · Cartagena · Santa Marta
)

# multiselect: varias opciones — devuelve lista
tipos_sel = st.sidebar.multiselect(
    "Tipo de propiedad",
    options=df["Tipo_propiedad"].unique().tolist(),
    default=df["Tipo_propiedad"].unique().tolist()
    # default = todas seleccionadas al inicio
)

# Aplicar filtros
dff = df.copy()
if ciudad_sel != "Todas":
    dff = dff[dff["Ciudad"] == ciudad_sel]
if tipos_sel:
    dff = dff[dff["Tipo_propiedad"].isin(tipos_sel)]

st.write("Mostrando", len(dff), "listings")

# Slider de rango — devuelve tupla (min, max)
# Precio real: 12.6 — 454.0 USD
precio_rango = st.sidebar.slider(
    "Rango de precio (USD)",
    min_value=12,
    max_value=454,
    value=(12, 454)
)

# Radio — devuelve el string seleccionado
superhost = st.sidebar.radio(
    "Superhost",
    options=["Todos", "Solo Si", "Solo No"]
)

# Slider simple — puntuacion minima (3.1 — 5.0)
punt_min = st.sidebar.slider(
    "Puntuacion minima",
    min_value=3.0, max_value=5.0,
    value=3.0, step=0.1
)

# Checkbox — devuelve True o False
mostrar_tabla = st.sidebar.checkbox("Mostrar tabla", value=True)

# Aplicar todos los filtros
dff = df[
    df["Precio"].between(precio_rango[0], precio_rango[1]) &
    (df["Puntuacion"] >= punt_min)
].copy()
if superhost == "Solo Si":  dff = dff[dff["Superhost"] == "Sí"]
if superhost == "Solo No":  dff = dff[dff["Superhost"] == "No"]
if mostrar_tabla:
    st.dataframe(dff.head(20), use_container_width=True)

# 4 metricas en columnas iguales
c1, c2, c3, c4 = st.columns(4)

# Datos reales del dataset Airbnb Colombia
c1.metric(
    label="Total listings",
    value=str(len(dff)) + " listings"
)
c2.metric(
    label="Precio promedio",
    value="USD " + str(round(dff["Precio"].mean(), 1)),
    delta=str(round(dff["Precio"].mean() - df["Precio"].mean(), 1)) + " vs global"
    # Precio global del dataset: 242.6 USD
)
c3.metric(
    label="Puntuacion media",
    value=str(round(dff["Puntuacion"].mean(), 2)) + " estrellas"
    # Puntuacion global: 4.38
)
pct_sh = round((dff["Superhost"] == "Si").mean() * 100)
c4.metric(
    label="Superhost",
    value=str(pct_sh) + "%"
    # Global: 51.5% son Superhost
)

st.divider()

# Columnas con proporciones distintas: 60% — 40%
col_izq, col_der = st.columns([3, 2])
with col_izq:
    st.subheader("Grafico principal aqui")
with col_der:
    st.subheader("Grafico secundario aqui")

st.divider()

sns.set_theme(style="whitegrid")
col1, col2 = st.columns(2)

with col1:
    st.subheader("Precio promedio por ciudad")
    # Orden real del dataset (mayor a menor):
    # Santa Marta 246.8 · Cali 244.1 · Cartagena 241.9
    # Medellin 241.0 · Bogota 239.5
    orden = (dff.groupby("Ciudad")["Precio"]
                .mean()
                .sort_values(ascending=False)
                .index.tolist())
    fig1, ax1 = plt.subplots(figsize=(6, 4))
    sns.barplot(data=dff, x="Ciudad", y="Precio",
                order=orden, palette="Blues_r",
                estimator="mean", errorbar=None, ax=ax1)
    ax1.set_xlabel("Ciudad")
    ax1.set_ylabel("Precio (USD)")
    ax1.tick_params(axis="x", rotation=20)
    ax1.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    st.pyplot(fig1)     # mostrar en Streamlit
    plt.close(fig1)     # liberar memoria — siempre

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

col3, col4 = st.columns(2)

with col3:
    st.subheader("Mapa de correlaciones")
    # Correlaciones reales:
    # Precio vs Habitaciones =  0.90
    # Precio vs Huespedes    =  0.69
    # Precio vs Puntuacion   = -0.54  (negativa — sorpresa)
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
    st.subheader("Precio: ciudad x tipo")
    # Resultado real: Casa en Cali = 261.8 USD (maximo)
    # Villa en Medellin = 232.5 USD (minimo)
    try:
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
    except:
        st.info("Selecciona mas ciudades para ver este grafico.")

# Tabla basica
st.dataframe(dff, use_container_width=True)

# Tabla con formato por columna
st.dataframe(
    dff[["Nombre","Ciudad","Tipo_propiedad",
         "Precio","Puntuacion","Superhost"]].head(50),
    use_container_width=True,
    column_config={
        "Precio": st.column_config.NumberColumn(
            "Precio (USD)",
            format="USD %.1f"
        ),
        "Puntuacion": st.column_config.NumberColumn(
            "Puntuacion",
            format="%.2f estrellas"
        ),
        "Superhost": st.column_config.CheckboxColumn(
            "Superhost?"
        ),
    },
    hide_index=True
)

# Tabla resumen por ciudad
st.subheader("Resumen por ciudad")
resumen = dff.groupby("Ciudad").agg(
    Listings      = ("ID",         "count"),
    Precio_Medio  = ("Precio",     "mean"),
    Precio_Median = ("Precio",     "median"),
    Puntuacion    = ("Puntuacion", "mean")
).round(2)
st.dataframe(resumen, use_container_width=True)

st.subheader("Exportar resultados")
col_csv, col_excel = st.columns(2)

with col_csv:
    csv_bytes = dff.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Descargar CSV filtrado",
        data=csv_bytes,
        file_name="airbnb_filtrado.csv",
        mime="text/csv",
        use_container_width=True
    )

with col_excel:
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        dff.to_excel(writer,
                     sheet_name="Datos filtrados",
                     index=False)
        resumen = dff.groupby("Ciudad").agg(
            Listings = ("ID",     "count"),
            Precio   = ("Precio", "mean")
        ).round(2)
        resumen.to_excel(writer, sheet_name="Resumen")
        tabla = pd.pivot_table(dff,
            index="Ciudad", columns="Tipo_propiedad",
            values="Precio", aggfunc="mean").round(2)
        tabla.to_excel(writer, sheet_name="Pivot")
    st.download_button(
        label="Descargar Excel 3 hojas",
        data=buffer.getvalue(),
        file_name="reporte_airbnb.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True
    )