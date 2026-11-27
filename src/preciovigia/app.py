"""Interfaz web local (Streamlit). Se lanza con run.bat o: streamlit run src/preciovigia/app.py"""
import sys
from pathlib import Path

# Permite ejecutar la app sin instalar el paquete
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st  # noqa: E402

from preciovigia.alerts import compare_suppliers, detect_increases  # noqa: E402
from preciovigia.importer import ImportError_, load_file  # noqa: E402
from preciovigia.matching import assign_canonical  # noqa: E402
from preciovigia.report import to_excel_bytes  # noqa: E402

DEMO = Path(__file__).resolve().parents[2] / "demo" / "albaranes_ejemplo.csv"

st.set_page_config(page_title="PrecioVigía", page_icon="🔎", layout="wide")
st.title("🔎 PrecioVigía")
st.caption("Descubre qué proveedores te han subido el precio. Todo se procesa en tu equipo.")

with st.sidebar:
    st.header("Datos")
    uploaded = st.file_uploader("Sube tus albaranes (.csv / .xlsx)", type=["csv", "xlsx", "xls"])
    use_demo = st.checkbox("Usar datos de ejemplo", value=uploaded is None)
    threshold = st.slider("Avisar si sube más de (%)", 1, 30, 5)
    st.markdown("**Columnas necesarias:** fecha, proveedor, producto, cantidad, precio_unitario")

try:
    if uploaded is not None:
        data = load_file(uploaded, uploaded.name)
    elif use_demo:
        data = load_file(str(DEMO))
    else:
        st.info("Sube un archivo o marca 'Usar datos de ejemplo'.")
        st.stop()
except ImportError_ as err:
    st.error(str(err))
    st.stop()

data = assign_canonical(data)
increases = detect_increases(data, threshold)
comparison = compare_suppliers(data)

c1, c2, c3 = st.columns(3)
c1.metric("Compras analizadas", len(data))
c2.metric("Productos con subida", len(increases))
c3.metric("Impacto mensual estimado", f"{increases['impacto_mensual_eur'].sum():,.2f} €")

tab1, tab2, tab3 = st.tabs(["📈 Subidas", "⚖️ Comparar proveedores", "📊 Evolución"])
with tab1:
    if increases.empty:
        st.success("No se detectan subidas por encima del umbral.")
    else:
        st.dataframe(increases, use_container_width=True, hide_index=True)
with tab2:
    if comparison.empty:
        st.info("Ningún producto se compra a 2 o más proveedores.")
    else:
        st.dataframe(comparison, use_container_width=True, hide_index=True)
with tab3:
    product = st.selectbox("Producto", sorted(data["producto_norm"].unique()))
    sel = data[data["producto_norm"] == product]
    chart = sel.pivot_table(index="fecha", columns="proveedor", values="precio_unitario")
    st.line_chart(chart)

st.download_button(
    "⬇️ Descargar informe Excel",
    data=to_excel_bytes(increases, comparison),
    file_name="informe_preciovigia.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
)
