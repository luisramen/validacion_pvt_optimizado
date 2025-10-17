# Sistema de Validación PVT - Interfaz Gráfica

## 📋 Descripción

Interfaz gráfica desarrollada con Streamlit para el sistema de validación de datos PVT (Presión-Volumen-Temperatura) utilizado en análisis petrofísicos.

## 🚀 Instalación

### 1. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 2. Ejecutar la aplicación

```bash
streamlit run src/gui/app.py
```

O desde la raíz del proyecto:

```bash
python -m streamlit run src/gui/app.py
```

La aplicación se abrirá automáticamente en tu navegador en `http://localhost:8501`

## 📁 Estructura del Proyecto

```
src/gui/
├── app.py                      # Aplicación principal
├── components/
│   ├── data_input.py          # Componente de carga de datos
│   ├── data_table.py          # Visualización de tablas
│   ├── test_selector.py       # Selector y ejecución de pruebas
│   └── results_viewer.py      # Visualización de resultados
└── utils/
    ├── session_state.py       # Manejo de estado de sesión
    └── export.py              # Utilidades de exportación
```

## 🎯 Funcionalidades

### 1. Carga de Datos

- **Desde Excel**: Carga archivos `.xlsx` con múltiples hojas
- **Entrada Manual**: Crea y edita tablas directamente en la interfaz
- **Validación Automática**: Verifica integridad y calidad de datos

### 2. Visualización de Datos

- Tablas interactivas con estadísticas
- Indicadores de validación en tiempo real
- Comparación entre tablas

### 3. Ejecución de Pruebas

Pruebas disponibles:

- ✅ **Función Y**: Cálculo de función Y a partir de presión
- ✅ **Balance de Materia**: Balance y cálculo de errores
- ✅ **Desigualdad**: Verificación de condiciones
- ✅ **Densidad**: Prueba de densidad del aceite
- ✅ **AVC**: Constantes de equilibrio (Agotamiento a Volumen Constante)
- ✅ **LD**: Constantes de equilibrio (Liberación Diferencial)
- ✅ **Ajuste**: Ajuste de propiedades PVT

### 4. Visualización de Resultados

- Tablas de resultados detalladas
- Gráficos interactivos (Matplotlib)
- Métricas y estadísticas
- Exportación a Excel y CSV

## 📊 Formato de Datos

### Archivo Excel

Tu archivo Excel debe contener las siguientes hojas según las pruebas:

#### Funcion Y
| Presión kg/cm2 | Vr |
|----------------|-----|
| 350.0 | 1.0 |
| 300.0 | 1.05 |

#### Balance
| Presión kg/cm2 | Bo m3/m3 | ρo g/cm3 | γg 1 | Rs m3/m3 | Bg m3/m3 |
|----------------|----------|----------|------|----------|----------|
| 350.0 | 1.45 | 0.75 | 0.85 | 180.0 | 0.005 |

#### Densidad
| Parámetro | Valor |
|-----------|-------|
| Densidad del aceite | 0.85 |
| API | 35.0 |

Y hojas adicionales para:
- **AN-LD**: Liberación diferencial
- **AV-AVC** o **GC-AVC**: Agotamiento a volumen constante
- **Ajuste**: Datos de ajuste

## 🎨 Uso de la Interfaz

### Paso 1: Cargar Datos

1. Navega a **"📊 Carga de Datos"**
2. Selecciona **"📁 Cargar desde Excel"** o **"✏️ Entrada Manual"**
3. Si cargas Excel: selecciona tu archivo
4. Si es manual: elige el tipo de datos y completa la tabla

### Paso 2: Verificar Datos

1. Ve a **"📋 Visualización de Datos"**
2. Selecciona una tabla en el sidebar
3. Revisa estadísticas y validaciones
4. Verifica que no haya errores críticos

### Paso 3: Ejecutar Pruebas

1. Navega a **"🧪 Ejecutar Pruebas"**
2. Selecciona las pruebas que deseas ejecutar (solo las que tienen datos disponibles)
3. Haz clic en **"▶️ Ejecutar Pruebas"**
4. Espera a que se completen

### Paso 4: Ver Resultados

1. Ve a **"📈 Ver Resultados"**
2. Revisa el resumen de ejecución
3. Explora los resultados detallados en las pestañas
4. Visualiza gráficos
5. Exporta resultados a Excel o CSV

## 🔧 Configuración

### Personalización

Puedes personalizar la aplicación editando:

- **`app.py`**: Configuración de página y navegación
- **`components/`**: Componentes individuales de la UI
- **`utils/session_state.py`**: Variables de estado

### Temas

Streamlit soporta temas claro y oscuro. Configúralos en:

```
Settings → Theme → Choose theme
```

## 📝 Notas Importantes

1. **Datos Temporales**: Los datos se almacenan en la sesión del navegador y se pierden al cerrar
2. **Archivos Grandes**: Para archivos muy grandes, considera aumentar el límite de memoria
3. **Validación**: Revisa siempre las advertencias de validación antes de ejecutar pruebas
4. **Exportación**: Guarda tus resultados antes de cerrar la aplicación

## 🐛 Solución de Problemas

### La aplicación no inicia

```bash
# Verifica que Streamlit esté instalado
pip install streamlit

# Intenta con:
python -m streamlit run src/gui/app.py
```

### Error al cargar archivos Excel

- Verifica que el archivo tenga extensión `.xlsx`
- Asegúrate de que las hojas tengan los nombres correctos
- Revisa que las columnas coincidan con los nombres esperados

### Pruebas no disponibles

- Verifica que hayas cargado todos los datos requeridos
- Revisa la sección de validación para ver qué datos faltan
- Consulta el resumen de pruebas para ver los requisitos

## 📞 Soporte

Para reportar problemas o sugerencias, contacta al equipo de desarrollo.

## 📄 Licencia

Este proyecto es de uso interno para análisis de datos PVT.
