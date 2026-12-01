
import streamlit as st
import duckdb
import pandas as pd
import numpy as np
import joblib
import json
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# ── Configuración de la aplicación ──────────────────

st.set_page_config(
    page_title='Telecom | Customer Churn',
    page_icon='📊',
    layout='wide'
)

# ── Funciones de carga ──────────────────────────────

@st.cache_data
def consultar(sql, parametros=()):
    with duckdb.connect('serving.db', read_only=True) as con:
        return con.execute(sql, parametros).df()


@st.cache_resource
def cargar_modelo():
    return joblib.load('modelo.joblib')


with open('configuracion_modelo.json', encoding='utf-8') as archivo:
    config = json.load(archivo)

modelo = cargar_modelo()

metricas = pd.read_csv('metricas_modelo.csv')
comparacion = pd.read_csv('comparacion_modelos.csv')
importancias = pd.read_csv('importancia_variables.csv')

# ── Encabezado ──────────────────────────────────────

if os.path.isfile('banner.png'):
    st.image('banner.png')

st.title('Telecom | Customer Churn')

st.markdown(
    'Análisis y predicción del abandono de clientes '
    'en una empresa de telecomunicaciones.'
)

st.caption(
    'Universidad de Guadalajara · '
    'Fundamentos de Ingeniería de Datos'
)

st.divider()

# ── Pestañas de navegación ──────────────────────────

tab1, tab2, tab3 = st.tabs([
    'Dashboard de abandono',
    'Predicción de clientes',
    'Machine Learning'
])

# ===================================================
# 1. DASHBOARD DE ABANDONO
# ===================================================

with tab1:

    st.header('Análisis de abandono')

    areas = consultar("""
        SELECT area
        FROM dim_area
        ORDER BY area
    """)['area'].tolist()

    area = st.selectbox(
        'Seleccionar área geográfica',
        ['Todas'] + areas
    )

    filtro = ''
    parametros = ()

    if area != 'Todas':
        filtro = 'WHERE a.area = ?'
        parametros = (area,)

    # ── Indicadores principales ────────────────────

    resumen = consultar(f"""
        SELECT
            COUNT(*) AS clientes,
            SUM(f.churn) AS abandonos,
            ROUND(AVG(f.churn) * 100, 2) AS tasa,
            ROUND(AVG(f.rev_mean), 2) AS ingreso
        FROM fact_telecom AS f
        JOIN dim_area AS a USING (area_id)
        {filtro}
    """, parametros)

    total = int(resumen['clientes'].iloc[0])
    abandonos = int(resumen['abandonos'].iloc[0])
    tasa = resumen['tasa'].iloc[0]
    ingreso = resumen['ingreso'].iloc[0]

    c1, c2, c3, c4 = st.columns(4)

    c1.metric('Total de clientes', f'{total:,}')
    c2.metric('Clientes con abandono', f'{abandonos:,}')
    c3.metric('Sin abandono', f'{total-abandonos:,}')
    c4.metric('Tasa de abandono', f'{tasa:.2f}%')

    st.caption(f'Ingreso mensual promedio: {ingreso:,.2f}')

    st.divider()

    # ── Gráfica 1: Abandono por área ────────────────

    churn_area = consultar(f"""
        SELECT
            a.area,
            COUNT(*) AS clientes,
            ROUND(AVG(f.churn) * 100, 2) AS tasa_abandono
        FROM fact_telecom AS f
        JOIN dim_area AS a USING (area_id)
        {filtro}
        GROUP BY a.area
        ORDER BY tasa_abandono DESC
    """, parametros)

    st.subheader('Tasa de abandono por área geográfica')

    st.bar_chart(
        churn_area,
        x='area',
        y='tasa_abandono',
        horizontal=True,
        sort='-tasa_abandono',
        color='#005391'
    )

    st.caption('Porcentaje de clientes con abandono por área.')

    # ── Gráfica 2: Tipo de dispositivo ──────────────

    churn_equipo = consultar(f"""
        SELECT
            e.refurb_new AS equipo,
            ROUND(AVG(f.churn) * 100, 2) AS tasa_abandono
        FROM fact_telecom AS f
        JOIN dim_equipo AS e USING (equipo_id)
        JOIN dim_area AS a USING (area_id)
        {filtro}
        GROUP BY e.refurb_new
    """, parametros)

    # ── Gráfica 3: Perfil comercial ────────────────

    churn_perfil = consultar(f"""
        SELECT
            p.asl_flag AS perfil,
            ROUND(AVG(f.churn) * 100, 2) AS tasa_abandono
        FROM fact_telecom AS f
        JOIN dim_perfil AS p USING (perfil_id)
        JOIN dim_area AS a USING (area_id)
        {filtro}
        GROUP BY p.asl_flag
    """, parametros)

    col1, col2 = st.columns(2)

    with col1:
        st.subheader('Abandono por tipo de equipo')

        st.bar_chart(
            churn_equipo,
            x='equipo',
            y='tasa_abandono',
            color='#005391'
        )

    with col2:
        st.subheader('Abandono por límite de gasto')

        st.bar_chart(
            churn_perfil,
            x='perfil',
            y='tasa_abandono',
            color='#E67E22'
        )

    # ── Gráfica 4: Antigüedad del cliente ───────────

    churn_antiguedad = consultar(f"""
        SELECT
            CASE
                WHEN f.months <= 12 THEN '01. Hasta 12 meses'
                WHEN f.months <= 24 THEN '02. De 13 a 24 meses'
                WHEN f.months <= 36 THEN '03. De 25 a 36 meses'
                ELSE '04. Más de 36 meses'
            END AS antiguedad,
            ROUND(AVG(f.churn) * 100, 2) AS tasa_abandono
        FROM fact_telecom AS f
        JOIN dim_area AS a USING (area_id)
        {filtro}
        GROUP BY antiguedad
        ORDER BY antiguedad
    """, parametros)

    st.subheader('Abandono según antigüedad del cliente')

    st.bar_chart(
        churn_antiguedad,
        x='antiguedad',
        y='tasa_abandono',
        color='#005391'
    )

    # ── Gráfica 5: Consumo promedio ────────────────

    consumo = consultar(f"""
        SELECT
            CASE
                WHEN f.churn = 1 THEN 'Con abandono'
                ELSE 'Sin abandono'
            END AS estado,
            ROUND(AVG(f.mou_mean), 2) AS minutos_promedio
        FROM fact_telecom AS f
        JOIN dim_area AS a USING (area_id)
        {filtro}
        GROUP BY estado
    """, parametros)

    st.subheader('Consumo promedio según abandono')

    st.bar_chart(
        consumo,
        x='estado',
        y='minutos_promedio',
        color='#16A085'
    )

    st.caption('Fuente: serving.db · Esquema estrella.')

# ===================================================
# 2. PREDICCIÓN DE CLIENTES
# ===================================================

with tab2:

    st.header('Predicción de abandono')

    st.write(
        'Estimación del riesgo de abandono entre '
        '31 y 60 días después de la fecha de observación.'
    )

    st.info(
        'Selecciona un perfil histórico como punto de partida '
        'y modifica sus características para simular una predicción.'
    )

    clientes = consultar("""
        SELECT customer_id
        FROM dim_cliente
        ORDER BY customer_id
        LIMIT 1000
    """)['customer_id'].tolist()

    cliente_id = st.selectbox(
        'Seleccionar cliente de ejemplo',
        clientes
    )

    perfil = consultar("""
        SELECT *
        FROM vw_telecom_ml
        WHERE customer_id = ?
    """, (cliente_id,))

    entrada = perfil[config['variables_predictoras']].copy()

    campos = {
        'rev_mean': 'Ingreso mensual promedio',
        'mou_mean': 'Minutos de uso mensual',
        'change_rev': 'Cambio en ingresos',
        'change_mou': 'Cambio en minutos de uso',
        'custcare_mean': 'Llamadas a atención al cliente',
        'drop_vce_mean': 'Llamadas interrumpidas'
    }

    with st.form('formulario_prediccion'):

        st.subheader('Características del cliente')

        columnas_form = st.columns(2)

        for i, (variable, etiqueta) in enumerate(campos.items()):

            valor = entrada[variable].iloc[0]

            with columnas_form[i % 2]:

                modificar = st.checkbox(
                    f'Modificar {etiqueta.lower()}',
                    key=f'modificar_{variable}'
                )

                if modificar:

                    nuevo_valor = st.number_input(
                        etiqueta,
                        value=float(valor) if pd.notna(valor) else 0.0,
                        key=f'{cliente_id}_{variable}'
                    )

                    entrada.loc[:, variable] = nuevo_valor

                else:

                    st.write(
                        f'**{etiqueta}:** '
                        f'{valor:.2f}' if pd.notna(valor)
                        else f'**{etiqueta}:** No disponible'
                    )

        st.caption(
            'Las demás variables conservan los valores '
            'del perfil seleccionado.'
        )

        predecir = st.form_submit_button('Estimar riesgo de abandono')

    if predecir:

        probabilidad = float(
            modelo.predict_proba(entrada)[0, 1]
        )

        prediccion = int(modelo.predict(entrada)[0])

        st.divider()

        c1, c2 = st.columns(2)

        c1.metric(
            'Probabilidad estimada de abandono',
            f'{probabilidad * 100:.2f}%'
        )

        c2.metric(
            'Clasificación',
            'Con riesgo de abandono'
            if prediccion == 1
            else 'Sin alerta de abandono'
        )

        st.progress(probabilidad)

        st.caption(
            'Umbral de clasificación: 0.50. '
            'Resultado estimado por XGBoost.'
        )

        if prediccion == 1:
            st.warning(
                'El perfil podría ser considerado para '
                'una revisión preventiva de retención.'
            )
        else:
            st.success(
                'El modelo no genera una alerta con '
                'las características proporcionadas.'
            )

        st.caption(
            'Prototipo académico. Las probabilidades no han '
            'sido validadas para su uso en producción.'
        )

# ===================================================
# 3. RESULTADOS DE MACHINE LEARNING
# ===================================================

with tab3:

    st.header('Evaluación del modelo predictivo')

    st.write(f'**Modelo seleccionado:** {config["modelo"]}')

    c1, c2, c3 = st.columns(3)

    c1.metric(
        'Entrenamiento',
        f'{config["registros_entrenamiento"]:,}'
    )

    c2.metric(
        'Prueba',
        f'{config["registros_prueba"]:,}'
    )

    c3.metric(
        'Variables predictoras',
        len(config['variables_predictoras'])
    )

    st.divider()

    st.subheader('Métricas del conjunto de prueba')

    resultado = metricas.iloc[0]

    cols = st.columns(5)

    for columna, metrica in zip(
        cols,
        ['Accuracy', 'Precision', 'Recall', 'F1-score', 'ROC-AUC']
    ):
        columna.metric(
            metrica,
            f'{resultado[metrica]:.4f}'
        )

    st.write(
        f'**Brier score:** {resultado["Brier score"]:.4f}'
    )

    st.subheader('Comparación de modelos')

    st.dataframe(
        comparacion[
            ['Modelo', 'accuracy', 'precision',
             'recall', 'f1', 'roc_auc']
        ].round(4),
        hide_index=True,
        use_container_width=True
    )

    st.bar_chart(
        comparacion,
        x='Modelo',
        y='roc_auc',
        color='#005391'
    )

    st.caption(
        'Resultados de validación cruzada de cinco particiones.'
    )

    st.write(
        f'**ROC-AUC optimizado en validación:** '
        f'{config["roc_auc_cv"]:.4f}'
    )

    st.subheader('Características de mayor importancia')

    top = importancias.head(15)

    st.bar_chart(
        top,
        x='Variable',
        y='Importancia',
        horizontal=True,
        sort='-Importancia',
        color='#16A085'
    )

    st.caption(
        'La importancia predictiva no implica causalidad.'
    )

    with st.expander('Hiperparámetros del modelo'):
        st.json(config['hiperparametros'])

    st.info(
        'El modelo presenta capacidad predictiva moderada. '
        'Se requiere validación adicional antes de utilizarlo '
        'en decisiones comerciales reales.'
    )

# ── Pie de página ──────────────────────────────────

st.divider()

st.caption(
    'Fuente: GCI World 2026 — Matsuo-Iwasawa Lab, '
    'The University of Tokyo.'
)

st.caption(
    'Pipeline: RAW → EXTRACTED → TRANSFORMED → '
    'SERVING → Machine Learning y Streamlit.'
)
