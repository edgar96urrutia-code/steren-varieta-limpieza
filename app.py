
import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime
from zoneinfo import ZoneInfo

# ==========================================
# CONFIGURACIÓN GENERAL
# ==========================================

st.set_page_config(
    page_title="STEREN VARIETA | Limpieza",
    page_icon="🧹",
    layout="wide"
)

DB_NAME = "limpieza_varieta.db"
TIENDA = "STEREN VARIETA"
ASESORES = [
    "Asesor 1",
    "Asesor 2",
    "Asesor 3",
    "Asesor 4"
]

ACTIVIDADES = [
    "Limpieza de mostradores y superficies",
    "Limpieza y organización de productos",
    "Limpieza de vitrinas y exhibidores",
    "Limpieza de equipos de demostración",
    "Organización de bodega y espacios de trabajo",
    "Limpieza de pisos",
    "Limpieza de caja y área de atención",
    "Revisión general de orden y presentación"
]

# ==========================================
# BASE DE DATOS
# ==========================================

def conectar():
    return sqlite3.connect(DB_NAME)

def crear_tabla():
    with conectar() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS limpiezas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tienda TEXT,
                asesor TEXT,
                fecha TEXT,
                hora TEXT,
                actividades TEXT,
                observaciones TEXT,
                estado TEXT
            )
        """)

crear_tabla()

# ==========================================
# ESTILOS
# ==========================================

st.markdown("""
<style>
    .stApp {
        background-color: #f5f6f8;
    }
    .titulo {
        background: #171717;
        padding: 22px;
        border-radius: 12px;
        margin-bottom: 20px;
    }
    .titulo h1 {
        color: white;
        margin: 0;
    }
    .titulo span {
        color: #ff7900;
        font-weight: bold;
    }
    div.stButton > button[kind="primary"] {
        background-color: #ff7900;
        border-color: #ff7900;
        color: white;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# ENCABEZADO
# ==========================================

st.markdown("""
<div class="titulo">
    <h1>STEREN <span>VARIETA</span></h1>
    <p style="color:white;margin-bottom:0;">
        CONTROL DIARIO DE LIMPIEZA
    </p>
</div>
""", unsafe_allow_html=True)

# ==========================================
# MENÚ
# ==========================================

seccion = st.sidebar.radio(
    "MENÚ PRINCIPAL",
    ["Registrar limpieza", "Panel de supervisión", "Historial"]
)

st.sidebar.markdown("---")
st.sidebar.write("🧹 Sistema de limpieza")
st.sidebar.write("Tienda: STEREN VARIETA")

# ==========================================
# REGISTRO DE LIMPIEZA
# ==========================================

if seccion == "Registrar limpieza":

    st.subheader("🧹 Registro diario")
    st.write("Selecciona tu nombre y completa todas las actividades.")

    asesor = st.selectbox(
        "Selecciona tu nombre",
        ASESORES
    )

    ahora = datetime.now(ZoneInfo("America/Guatemala"))
    fecha_hoy = ahora.strftime("%Y-%m-%d")

    st.info(f"📅 Fecha de registro: {ahora.strftime('%d/%m/%Y')}")

    st.markdown("### Checklist de limpieza")

    with st.form("formulario_limpieza"):

        completadas = []

        for i, actividad in enumerate(ACTIVIDADES):
            valor = st.checkbox(
                actividad,
                key=f"actividad_{i}"
            )
            completadas.append(valor)

        st.markdown("---")

        observaciones = st.text_area(
            "Observaciones (opcional)",
            placeholder="Escribe aquí cualquier detalle..."
        )

        enviar = st.form_submit_button(
            "✅ FINALIZAR Y REGISTRAR LIMPIEZA",
            use_container_width=True,
            type="primary"
        )

        if enviar:

            if not all(completadas):
                st.error(
                    "Debes completar todas las actividades antes de registrar."
                )

            else:
                hora = ahora.strftime("%H:%M:%S")
                actividades_texto = " | ".join(ACTIVIDADES)

                with conectar() as conn:
                    existente = conn.execute("""
                        SELECT id FROM limpiezas
                        WHERE asesor = ? AND fecha = ?
                    """, (asesor, fecha_hoy)).fetchone()

                    if existente:
                        st.warning(
                            "Este asesor ya registró su limpieza de hoy."
                        )
                    else:
                        conn.execute("""
                            INSERT INTO limpiezas
                            (tienda, asesor, fecha, hora,
                             actividades, observaciones, estado)
                            VALUES (?, ?, ?, ?, ?, ?, ?)
                        """, (
                            TIENDA,
                            asesor,
                            fecha_hoy,
                            hora,
                            actividades_texto,
                            observaciones,
                            "Completada"
                        ))

                        st.success(
                            f"¡Excelente {asesor}! "
                            "Tu limpieza quedó registrada correctamente."
                        )
                        st.balloons()

# ==========================================
# PANEL DE SUPERVISIÓN
# ==========================================

elif seccion == "Panel de supervisión":

    st.subheader("📊 Panel de supervisión")
    st.caption("Resumen de cumplimiento de STEREN VARIETA")

    hoy = datetime.now(
        ZoneInfo("America/Guatemala")
    ).strftime("%Y-%m-%d")

    with conectar() as conn:
        df = pd.read_sql_query(
            "SELECT * FROM limpiezas WHERE fecha = ?",
            conn,
            params=(hoy,)
        )

    total = len(ASESORES)
    realizadas = df["asesor"].nunique() if not df.empty else 0
    pendientes = max(total - realizadas, 0)
    porcentaje = (realizadas / total * 100) if total else 0

    c1, c2, c3 = st.columns(3)

    c1.metric("Asesores", total)
    c2.metric("Limpiezas completadas", realizadas)
    c3.metric("Pendientes", pendientes)

    st.progress(porcentaje / 100)
    st.write(f"**Cumplimiento diario: {porcentaje:.1f}%**")

    st.markdown("---")
    st.markdown("### Estado de los asesores")

    for asesor in ASESORES:
        registro = (
            not df.empty and
            asesor in df["asesor"].values
        )

        if registro:
            fila = df[df["asesor"] == asesor].iloc[0]
            st.success(
                f"✅ {asesor} — Completada a las {fila['hora']}"
            )
        else:
            st.warning(f"⏳ {asesor} — Pendiente")

# ==========================================
# HISTORIAL
# ==========================================

elif seccion == "Historial":

    st.subheader("📋 Historial de limpiezas")

    with conectar() as conn:
        df = pd.read_sql_query(
            "SELECT * FROM limpiezas ORDER BY fecha DESC, hora DESC",
            conn
        )

    if df.empty:
        st.info("Todavía no existen registros.")
    else:

        df["fecha"] = pd.to_datetime(df["fecha"]).dt.date

        fecha_inicio = st.date_input(
            "Desde",
            value=df["fecha"].min()
        )

        fecha_fin = st.date_input(
            "Hasta",
            value=df["fecha"].max()
        )

        filtrado = df[
            (df["fecha"] >= fecha_inicio) &
            (df["fecha"] <= fecha_fin)
        ]

        st.dataframe(
            filtrado[
                ["tienda", "asesor", "fecha", "hora",
                 "estado", "observaciones"]
            ],
            use_container_width=True,
            hide_index=True
        )

        csv = filtrado.to_csv(index=False).encode("utf-8-sig")

        st.download_button(
            "📥 Descargar reporte CSV para Excel",
            data=csv,
            file_name="reporte_limpieza_varieta.csv",
            mime="text/csv"
        )

st.markdown("---")
st.caption("STEREN VARIETA | Control interno de limpieza")
