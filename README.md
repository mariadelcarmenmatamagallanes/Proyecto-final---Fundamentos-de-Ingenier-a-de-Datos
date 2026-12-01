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

## Configuración de rutas

Las rutas de las capas del pipeline se construyen a partir de
`PROYECTO_BASE`, definido en `Utilidades/utils.py`. Mantén la estructura
de carpetas del repositorio: cada etapa lee los resultados de la anterior,
así que una ruta incorrecta impide generar las capas siguientes.

### Opción A: Google Colab + Google Drive

1. Coloca la carpeta del proyecto en `Mi unidad/GCI_Final` de Google
   Drive, de modo que quede en
   `/content/drive/MyDrive/GCI_Final`.
2. Monta Drive e importa las utilidades al inicio de cada notebook:

   ```python
   from google.colab import drive
   drive.mount('/content/drive')

   import sys
   sys.path.append('/content/drive/MyDrive/GCI_Final/Utilidades')
   from utils import PROYECTO_BASE, inspeccionar_dataset, listar_tablas
   ```

3. Ejecuta los notebooks en el orden indicado en «Flujo del proyecto».

`PROYECTO_BASE` ya está configurado con esa ruta en `utils.py`. Si usas
otro nombre o ubicación para la carpeta, actualiza tanto `PROYECTO_BASE`
como la ruta de `sys.path.append` en los notebooks.

### Opción B: ejecución local

1. Clona o descarga el repositorio y conserva su estructura de carpetas.
2. En `Utilidades/utils.py`, cambia `PROYECTO_BASE` para que apunte a la
   carpeta raíz local del proyecto. Por ejemplo:

   ```python
   PROYECTO_BASE = '/home/tu_usuario/GCI_Final'  # Linux/macOS
   # Windows: PROYECTO_BASE = 'C:/Users/TuNombre/GCI_Final'
   ```

   Usa la ruta real de la carpeta, aunque no se llame `GCI_Final`.
3. Los notebooks también contienen código específico de Colab. Para
   ejecutarlos localmente, omite la importación de `google.colab` y
   `drive.mount`, y cambia en las celdas de configuración la ruta fija de
   `sys.path.append` por la ruta local a `Utilidades`. Por ejemplo:

   ```python
   import sys
   sys.path.append('/home/tu_usuario/GCI_Final/Utilidades')
   from utils import PROYECTO_BASE, inspeccionar_dataset, listar_tablas
   ```

   En Windows, usa la ruta local correspondiente, por ejemplo
   `C:/Users/TuNombre/GCI_Final/Utilidades`.
4. Coloca los CSV de entrada en `Ingesta_de_Datos/Datasets_raw/` y
   ejecuta los notebooks en el orden indicado en «Flujo del proyecto».

Las rutas de datos esperadas por el pipeline son:
`Ingesta_de_Datos/Datasets_raw/` y `Ingesta_de_Datos/Base_de_datos/`;
`Extraccion_de_Datos/Logs/`, `Exportaciones/` y `Respaldos/`;
`Transformacion_de_Datos/Processed/`, `Logs/` y `Reportes/`; y
`Modelado_de_Datos/`.

## Ejecutar Streamlit sin configurar las rutas del pipeline

También puedes abrir la [versión desplegada en Streamlit](https://proyecto-final---fundamentos-de-ingenier-a-de-datos-itddcas46g.streamlit.app/) sin instalar dependencias ni configurar las rutas localmente.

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
