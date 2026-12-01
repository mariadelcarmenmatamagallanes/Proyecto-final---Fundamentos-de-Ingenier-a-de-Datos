# Proyecto final — Fundamentos de Ingeniería de Datos

Proyecto académico de análisis y predicción de abandono de clientes de
telecomunicaciones. El flujo de datos se implementa en notebooks de
`Codes/` y la aplicación de consulta y predicción se encuentra en
`streamlit/`.

## Flujo del proyecto

Ejecuta los notebooks en este orden para generar cada capa antes de
consumirla:

1. `Codes/INGESTA.ipynb`: carga los CSV y genera la base SQLite de la
   capa RAW.
2. `Codes/EXTRACCION.ipynb`: crea la capa EXTRACTED, registra cambios
   (CDC) y genera respaldos y logs.
3. `Codes/TRANSFORMACION.ipynb`: limpia y transforma los datos, y
   guarda el resultado en Parquet.
4. `Codes/MODELADO.ipynb`: construye la base DuckDB de la capa SERVING.
5. `Codes/MACHINE_LEARNING.ipynb`: entrena y evalúa los modelos, y
   exporta los artefactos que consume la aplicación.
6. `Codes/STREAMLIT.ipynb`: contiene consultas y análisis exploratorios
   relacionados con el dashboard.

Los notebooks están preparados para Google Colab y montan Google Drive.
`Utilidades/utils.py` define `PROYECTO_BASE` como
`/content/drive/MyDrive/GCI_Final`; por ello, coloca allí el contenido
del proyecto antes de ejecutarlos. También importan `utils.py` desde
`GCI_Final/Utilidades`.

## Ejecutar la aplicación

Desde la raíz del repositorio, instala las dependencias de la aplicación
y levántala con Streamlit:

```bash
python -m pip install -r streamlit/requirements.txt
streamlit run streamlit/app.py
```

La aplicación cambia su directorio de trabajo al de `streamlit/app.py`
al iniciar. Por eso encuentra `serving.db`, `modelo.joblib`,
`configuracion_modelo.json` y los CSV de métricas dentro de `streamlit/`
al descargar el repositorio; no requiere que ajustes rutas de Google
Drive para ejecutar la app. Estos archivos se generan o actualizan en
los notebooks de modelado y Machine Learning; si vuelves a entrenar el
modelo, ejecuta `Codes/MACHINE_LEARNING.ipynb` antes de iniciar la
aplicación.
