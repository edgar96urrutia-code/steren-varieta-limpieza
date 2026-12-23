
import streamlit as st
import sqlite3
import pandas as pd
import json
from datetime import datetime
from zoneinfo import ZoneInfo

# ==========================================
# CONFIGURACIÓN
# ==========================================

st.set_page_config(
    page_title="STEREN VARIETA | Limpieza",
    page_icon="🧹",
    layout="wide"
)

DB_NAME = "limpieza_varieta.db"
ZONA = ZoneInfo("America/Guatemala")
TIENDA = "STEREN VARIETA"

# Calendario semanal
RESPONSABLES = {
    0: ["Alexander"],
    1: ["Doña Lubia"],
    2: ["Mariel"],
    3: ["Doña Lubia"],
    4: ["Helen"],
    5: ["Doña Lubia", "Edgar"],
    6: ["Juan"]
}

DIAS = [
    "Lunes", "Martes", "Miércoles", "Jueves",
    "Viernes", "Sábado", "Domingo"
]

ACTIVIDADES = {
    "PISO DE VENTA": [
        "Pasar mopa",
        "Trapear",
        "Sacar bolsas de basura"
    ],
    "BODEGA": [
        "Sacar bolsas de basura",
        "Limpiar microondas",
        "Limpiar mesa"
    ]
}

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
                estado TEXT,
                UNIQUE(asesor, fecha)
            )
        """)

crear_tabla()

# ==========================================
# FECHA Y RESPONSABLES
# ==========================================

ahora = datetime.now(ZONA)
fecha_hoy = ahora.strftime("%Y-%m-%d")
dia_numero = ahora.weekday()
dia_nombre = DIAS[dia_numero]

responsables_hoy = RESPONSABLES[dia_numero]

# ==========================================
# DISEÑO
# ==========================================

st.markdown("""
<style>
.stApp {
    background-color: #f4f6f8;
}
.titulo {
    background: #171717;
    padding: 25px;
    border-radius: 14px;
    margin-bottom: 20px;
}
.titulo h1 {
    color: white;
    margin: 0;
    font-size: 32px;
}
.titulo span {
    color: #00a5d9;
}
.titulo p {
    color: white;
    margin-bottom: 0;
}
.seccion {
    background: #087fae;
    color: white;
    padding: 10px 15px;
    border-radius: 8px;
    font-weight: bold;
}
div.stButton > button[kind="primary"],
div.stFormSubmitButton > button {
    background-color: #0789bd;
    color: white;
    border-radius: 8px;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="titulo">
    <h1>STEREN <span>VARIETA</span></h1>
    <p>PLAN Y CONTROL DIARIO DE LIMPIEZA</p>
</div>
""", unsafe_allow_html=True)

st.sidebar.title("🧹 STEREN VARIETA")

seccion = st.sidebar.radio(
    "MENÚ PRINCIPAL",
    [
        "Registrar limpieza",
        "Panel de supervisión",
        "Historial",
        "Plan semanal"
    ]
)

st.sidebar.markdown("---")
st.sidebar.write(f"📅 {ahora.strftime('%d/%m/%Y')}")
st.sidebar.write(f"📍 {TIENDA}")

# ==========================================
# CONSULTAS
# ==========================================

def obtener_registros(fecha=None):
    with conectar() as conn:
        if fecha:
            return pd.read_sql_query(
                "SELECT * FROM limpiezas WHERE fecha = ?",
                conn,
                params=(fecha,)
            )
        return pd.read_sql_query(
            "SELECT * FROM limpiezas ORDER BY fecha DESC, hora DESC",
            conn
        )

# ==========================================
# REGISTRO INDIVIDUAL
# ==========================================

if seccion == "Registrar limpieza":

    st.subheader("🧹 Registro de limpieza diaria")

    st.info(
        f"Hoy es {dia_nombre}, "
        f"{ahora.strftime('%d/%m/%Y')}"
    )

    st.markdown("### Responsables asignados")

    for responsable in responsables_hoy:
        st.write(f"👤 **{responsable}**")

    st.markdown("---")

    asesor = st.selectbox(
        "Selecciona tu nombre",
        responsables_hoy
    )

    registros_hoy = obtener_registros(fecha_hoy)

    ya_registro = (
        not registros_hoy.empty
        and asesor in registros_hoy["asesor"].values
    )

    if ya_registro:
        fila = registros_hoy[
            registros_hoy["asesor"] == asesor
        ].iloc[0]

        st.success(
            f"✅ {asesor}, tu limpieza ya fue registrada "
            f"a las {fila['hora']}."
        )
        st.info("Tu registro individual ya está guardado.")

    else:

        st.markdown("### Checklist de actividades")

        with st.form("formulario_limpieza"):

            respuestas = {}

            for categoria, actividades in ACTIVIDADES.items():

                st.markdown(
                    f'<div class="seccion">{categoria}</div>',
                    unsafe_allow_html=True
                )

                for i, actividad in enumerate(actividades):
                    respuestas[actividad] = st.checkbox(
                        actividad,
                        key=f"{asesor}_{categoria}_{i}"
                    )

            st.markdown("---")

            observaciones = st.text_area(
                "Observaciones (opcional)",
                placeholder="Escribe alguna novedad..."
            )

            enviar = st.form_submit_button(
                "✅ FINALIZAR MI LIMPIEZA",
                use_container_width=True
            )

            if enviar:

                if not all(respuestas.values()):
                    st.error(
                        "Debes completar todas las actividades "
                        "antes de enviar tu registro."
                    )

                else:
                    hora_registro = datetime.now(ZONA).strftime(
                        "%H:%M:%S"
                    )

                    actividades_json = json.dumps(
                        list(respuestas.keys()),
                        ensure_ascii=False
                    )

                    try:
                        with conectar() as conn:
                            conn.execute("""
                                INSERT INTO limpiezas
                                (tienda, asesor, fecha, hora,
                                 actividades, observaciones, estado)
                                VALUES (?, ?, ?, ?, ?, ?, ?)
                            """, (
                                TIENDA,
                                asesor,
                                fecha_hoy,
                                hora_registro,
                                actividades_json,
                                observaciones,
                                "Completada"
                            ))

                        st.success(
                            f"¡Excelente, {asesor}! "
                            "Tu limpieza quedó registrada."
                        )
                        st.balloons()
                        st.rerun()

                    except sqlite3.IntegrityError:
                        st.error(
                            "Ya existe un registro de limpieza "
                            "para este asesor y fecha."
                        )

# ==========================================
# PANEL DE SUPERVISIÓN
# ==========================================

elif seccion == "Panel de supervisión":

    st.subheader("📊 Panel de supervisión")
    st.caption("Cumplimiento diario - STEREN VARIETA")

    df = obtener_registros(fecha_hoy)

    realizadas = (
        df["asesor"].nunique() if not df.empty else 0
    )

    total = len(responsables_hoy)
    pendientes = total - realizadas
    porcentaje = realizadas / total if total else 0

    c1, c2, c3 = st.columns(3)

    c1.metric("Responsables del día", total)
    c2.metric("Limpiezas completadas", realizadas)
    c3.metric("Pendientes", pendientes)

    st.progress(porcentaje)

    st.write(
        f"**Cumplimiento: {porcentaje * 100:.1f}%**"
    )

    st.markdown("---")
    st.markdown("### Estado por responsable")

    for persona in responsables_hoy:

        if not df.empty and persona in df["asesor"].values:

            fila = df[df["asesor"] == persona].iloc[0]

            st.success(
                f"✅ {persona} — Completada "
                f"a las {fila['hora']}"
            )

        else:
            st.warning(f"⏳ {persona} — Pendiente")

    st.markdown("---")
    st.markdown("### Resumen semanal")

    df_semana = obtener_registros()

    if not df_semana.empty:
        df_semana["fecha"] = pd.to_datetime(
            df_semana["fecha"]
        )

        inicio_semana = (
            ahora.date() - pd.Timedelta(days=dia_numero)
        )

        df_semana = df_semana[
            df_semana["fecha"].dt.date >= inicio_semana
        ]

        st.write(
            f"Registros de la semana: **{len(df_semana)}**"
        )

# ==========================================
# HISTORIAL
# ==========================================

elif seccion == "Historial":

    st.subheader("📋 Historial de limpiezas")

    df = obtener_registros()

    if df.empty:
        st.info("Todavía no existen registros.")

    else:

        fechas = sorted(df["fecha"].unique(), reverse=True)

        fecha_seleccionada = st.selectbox(
            "Filtrar por fecha",
            ["Todas"] + list(fechas)
        )

        if fecha_seleccionada != "Todas":
            df = df[df["fecha"] == fecha_seleccionada]

        asesor_seleccionado = st.selectbox(
            "Filtrar por asesor",
            ["Todos"] + sorted(df["asesor"].unique().tolist())
        )

        if asesor_seleccionado != "Todos":
            df = df[df["asesor"] == asesor_seleccionado]

        st.dataframe(
            df[
                [
                    "tienda",
                    "asesor",
                    "fecha",
                    "hora",
                    "estado",
                    "observaciones"
                ]
            ],
            use_container_width=True,
            hide_index=True
        )

        csv = df.to_csv(index=False).encode("utf-8-sig")

        st.download_button(
            "📥 Descargar reporte para Excel",
            data=csv,
            file_name="limpieza_steren_varieta.csv",
            mime="text/csv"
        )

# ==========================================
# PLAN SEMANAL
# ==========================================

elif seccion == "Plan semanal":

    st.subheader("📅 Plan semanal de limpieza")

    for numero, dia in enumerate(DIAS):

        responsables = RESPONSABLES[numero]

        with st.container(border=True):

            st.markdown(f"### {dia}")

            for persona in responsables:
                st.write(f"👤 {persona}")

            if numero == dia_numero:
                st.caption("📍 Día actual")

st.markdown("---")

st.caption(
    "STEREN VARIETA | Orden, limpieza y compromiso con nuestra tienda."
)
