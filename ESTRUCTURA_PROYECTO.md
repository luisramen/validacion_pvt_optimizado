# 📁 Estructura Completa del Proyecto

## 🏗️ Arquitectura General

```
validacion_pvt_optimizado/
├── data/                           # Archivos de datos de ejemplo
│   ├── datos prueba.xlsx
│   ├── datosv1 ejemplo.xlsx
│   └── datosv2 ejemplo.xlsx
│
├── src/                            # Código fuente
│   ├── gui/                        # 🆕 Interfaz gráfica (Streamlit)
│   │   ├── __init__.py
│   │   ├── app.py                  # Aplicación principal
│   │   ├── config.py               # Configuración de la GUI
│   │   │
│   │   ├── components/             # Componentes de la UI
│   │   │   ├── __init__.py
│   │   │   ├── data_input.py       # Carga de datos
│   │   │   ├── data_table.py       # Visualización de tablas
│   │   │   ├── test_selector.py    # Selector de pruebas
│   │   │   └── results_viewer.py   # Visualización de resultados
│   │   │
│   │   └── utils/                  # Utilidades de la GUI
│   │       ├── __init__.py
│   │       ├── session_state.py    # Manejo de estado
│   │       └── export.py           # Exportación de resultados
│   │
│   ├── ajuste_rsbo.py              # Ajuste de propiedades PVT
│   ├── const_eqavc_refactored.py   # Constantes de equilibrio AVC
│   ├── const_eqld_refactored.py    # Constantes de equilibrio LD
│   ├── data_loader.py              # Carga de datos desde Excel
│   ├── data_validator.py           # Validación de datos
│   ├── main_import_data.py         # Script principal (CLI)
│   └── pruebas_volumetricas.py     # Pruebas volumétricas
│
├── .streamlit/                     # 🆕 Configuración de Streamlit
│   └── config.toml
│
├── .gitignore
├── requirements.txt                # Dependencias (actualizado)
├── agents.md
├── README_GUI.md                   # 🆕 Documentación de la GUI
├── QUICK_START.md                  # 🆕 Guía de inicio rápido
├── ESTRUCTURA_PROYECTO.md          # 🆕 Este archivo
└── run_gui.bat                     # 🆕 Script de inicio (Windows)
```

---

## 📦 Módulos Principales

### 1. **Core (Lógica de Negocio)**

#### `pruebas_volumetricas.py`
- **Función Y**: Cálculo de función Y
- **Balance de Materia**: Cálculo de Rs y errores
- **Desigualdad**: Verificación de condiciones
- **Densidad**: Prueba de densidad del aceite

#### `const_eqavc_refactored.py`
- Constantes de equilibrio para Agotamiento a Volumen Constante (CVD)

#### `const_eqld_refactored.py`
- Constantes de equilibrio para Liberación Diferencial (DL)

#### `ajuste_rsbo.py`
- Ajuste de propiedades PVT (Rs, Bo)

#### `data_loader.py`
- Carga de datos desde archivos Excel
- Funciones especializadas para cada tipo de prueba
- Función `load_all_data()` para carga completa

#### `data_validator.py`
- Validación de DataFrames
- Detección de valores faltantes
- Verificación de tipos de datos
- Validación de rangos
- Detección de duplicados

---

### 2. **GUI (Interfaz Gráfica)** 🆕

#### `gui/app.py`
**Aplicación principal de Streamlit**
- Configuración de página
- Sistema de navegación
- Integración de componentes
- Página de inicio con documentación

**Páginas:**
- 🏠 Inicio
- 📊 Carga de Datos
- 📋 Visualización de Datos
- 🧪 Ejecutar Pruebas
- 📈 Ver Resultados

#### `gui/config.py`
**Configuración centralizada**
- Esquemas de datos
- Configuración de columnas
- Umbrales de validación
- Configuración de gráficos
- Textos de ayuda

#### `gui/components/data_input.py`
**Componente de carga de datos**
- Carga desde Excel
- Entrada manual con tablas editables
- Validación automática
- Resumen de datos cargados

**Funciones principales:**
- `render_data_input()`: Interfaz principal
- `render_excel_upload()`: Carga de archivos
- `render_manual_input()`: Entrada manual
- `process_loaded_data()`: Procesamiento y validación

#### `gui/components/data_table.py`
**Componente de visualización**
- Visualización de tablas
- Estadísticas descriptivas
- Indicadores de validación
- Comparación entre tablas

**Funciones principales:**
- `render_data_viewer()`: Visor principal
- `render_table_details()`: Detalles de tabla
- `render_table_statistics()`: Estadísticas
- `render_validation_summary()`: Resumen de validación

#### `gui/components/test_selector.py`
**Componente de selección de pruebas**
- Registro de pruebas disponibles
- Verificación de datos requeridos
- Ejecución de pruebas
- Barra de progreso

**Funciones principales:**
- `render_test_selector()`: Selector de pruebas
- `execute_tests()`: Ejecución de pruebas
- `render_test_summary()`: Resumen de disponibilidad

**Pruebas registradas:**
```python
REGISTERED_TESTS = [
    'Función Y',
    'Balance',
    'Desigualdad',
    'Densidad',
    'AVC',
    'LD',
    'Ajuste'
]
```

#### `gui/components/results_viewer.py`
**Componente de resultados**
- Visualización de resultados
- Gráficos interactivos (Matplotlib)
- Exportación a Excel/CSV
- Métricas y estadísticas

**Funciones principales:**
- `render_results_viewer()`: Visor principal
- `render_results_summary()`: Resumen de ejecución
- `render_detailed_results()`: Resultados detallados
- `render_funcion_y_plot()`: Gráfico Función Y
- `render_balance_plot()`: Gráfico Balance
- `render_desigualdad_plot()`: Gráfico Desigualdad

#### `gui/utils/session_state.py`
**Manejo de estado de sesión**
- Inicialización de variables
- Getters y setters para datos
- Gestión de resultados de pruebas
- Estado de disponibilidad de datos

**Variables de estado:**
- `data`: Diccionario de DataFrames
- `test_results`: Resultados de pruebas
- `selected_tests`: Pruebas seleccionadas
- `data_availability`: Disponibilidad de datos
- `validation_results`: Resultados de validación
- `execution_status`: Estado de ejecución

#### `gui/utils/export.py`
**Utilidades de exportación**
- Exportación a Excel
- Exportación a CSV
- Generación de nombres de archivo
- Creación de reportes resumen

**Funciones principales:**
- `export_results_to_excel()`: Exportar resultados
- `export_dataframe_to_csv()`: Exportar DataFrame
- `export_all_data_to_excel()`: Exportar todos los datos
- `create_summary_report()`: Crear resumen

---

## 🔄 Flujo de Datos

```
┌─────────────────┐
│  Archivo Excel  │
│   o Entrada     │
│    Manual       │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  data_loader    │
│  data_input     │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ data_validator  │
│ (Validación)    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ session_state   │
│ (Almacenamiento)│
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ test_selector   │
│ (Ejecución)     │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Funciones de    │
│ Prueba (Core)   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ results_viewer  │
│ (Visualización) │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  export.py      │
│ (Excel/CSV)     │
└─────────────────┘
```

---

## 🎨 Componentes de UI

### Layout Principal

```
┌──────────────────────────────────────────────────┐
│  🛢️ Sistema de Validación PVT                    │
├──────────────┬───────────────────────────────────┤
│              │                                   │
│  SIDEBAR     │        MAIN CONTENT               │
│              │                                   │
│  📍 Navegación│   [Contenido dinámico según      │
│  - Inicio    │    la página seleccionada]       │
│  - Carga     │                                   │
│  - Visual.   │                                   │
│  - Pruebas   │                                   │
│  - Resultados│                                   │
│              │                                   │
│  📊 Estado   │                                   │
│  - Tablas: 5 │                                   │
│  - Pruebas: 3│                                   │
│              │                                   │
│  🔄 Reiniciar│                                   │
│              │                                   │
└──────────────┴───────────────────────────────────┘
```

### Páginas

#### 1. Inicio (🏠)
- Bienvenida
- Instrucciones
- Guía rápida
- Datos de ejemplo

#### 2. Carga de Datos (📊)
- Botones: Excel / Manual
- Uploader o Editor
- Resumen de datos

#### 3. Visualización (📋)
- Selector de tabla (sidebar)
- Tabla con datos
- Estadísticas
- Validación

#### 4. Ejecutar Pruebas (🧪)
- Lista de pruebas con checkboxes
- Indicadores de disponibilidad
- Botón ejecutar
- Barra de progreso

#### 5. Ver Resultados (📈)
- Resumen de ejecución
- Botones de exportación
- Tabs con resultados
- Gráficos

---

## 🔌 Integración con Core

La GUI se integra con los módulos core existentes:

```python
# Importaciones en test_selector.py
from pruebas_volumetricas import (
    y_function,
    material_balance,
    inequality_check,
    density_test
)
from const_eqavc_refactored import calculate_complete_cvd_equilibrium_constants
from const_eqld_refactored import calculate_complete_equilibrium_constants
from ajuste_rsbo import adjust_pvt_properties
```

**No se modificó ningún módulo core**, solo se agregó la capa de GUI.

---

## 📊 Dependencias

### Actualizadas en `requirements.txt`:

```
# Existentes
numpy==2.3.3
pandas==2.3.3
openpyxl==3.1.5

# Nuevas
streamlit>=1.28.0
matplotlib>=3.7.0
```

---

## 🚀 Puntos de Entrada

### 1. **GUI (Recomendado)**
```bash
streamlit run src/gui/app.py
# o
run_gui.bat
```

### 2. **CLI (Existente)**
```bash
python src/main_import_data.py
```

---

## 📝 Archivos de Configuración

### `.streamlit/config.toml`
```toml
[theme]
primaryColor = "#FF4B4B"
backgroundColor = "#FFFFFF"

[server]
port = 8501
enableCORS = false
```

### `gui/config.py`
- Esquemas de datos
- Configuraciones de columnas
- Umbrales de validación
- Configuraciones de gráficos

---

## 🎯 Características Implementadas

### ✅ Carga de Datos
- [x] Carga desde Excel
- [x] Entrada manual con tablas editables
- [x] Validación automática
- [x] Soporte para múltiples hojas

### ✅ Visualización
- [x] Tablas interactivas
- [x] Estadísticas descriptivas
- [x] Indicadores de validación
- [x] Comparación de tablas

### ✅ Ejecución de Pruebas
- [x] 7 pruebas disponibles
- [x] Verificación de datos requeridos
- [x] Ejecución con barra de progreso
- [x] Manejo de errores

### ✅ Resultados
- [x] Visualización en tabs
- [x] Gráficos interactivos
- [x] Métricas y estadísticas
- [x] Exportación Excel/CSV

### ✅ UX/UI
- [x] Navegación intuitiva
- [x] Sidebar con estado
- [x] Mensajes de feedback
- [x] Documentación integrada

---

## 🔮 Posibles Extensiones Futuras

### Funcionalidades Adicionales:
- [ ] Guardar/cargar sesiones
- [ ] Historial de ejecuciones
- [ ] Comparación de resultados
- [ ] Gráficos con Plotly (interactivos)
- [ ] Exportación a PDF
- [ ] Temas personalizables
- [ ] Modo oscuro mejorado
- [ ] Autenticación de usuarios
- [ ] Base de datos para persistencia
- [ ] API REST

### Mejoras Técnicas:
- [ ] Tests unitarios para GUI
- [ ] Caché de resultados
- [ ] Procesamiento asíncrono
- [ ] Optimización de memoria
- [ ] Logging avanzado

---

## 📚 Documentación

- **README_GUI.md**: Documentación completa de la GUI
- **QUICK_START.md**: Guía de inicio rápido
- **ESTRUCTURA_PROYECTO.md**: Este archivo
- **agents.md**: Documentación original del proyecto

---

## 🎓 Tecnologías Utilizadas

- **Python 3.x**: Lenguaje principal
- **Streamlit**: Framework de GUI
- **Pandas**: Manipulación de datos
- **NumPy**: Cálculos numéricos
- **Matplotlib**: Visualización de datos
- **OpenPyXL**: Lectura/escritura de Excel

---

**Última actualización**: 2025-10-15
