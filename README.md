# Validación PVT Optimizado

Sistema de validación de datos PVT (Presión-Volumen-Temperatura) con interfaz gráfica.

## 📁 Estructura del Proyecto

```
validacion_pvt_optimizado/
├── src/                    # Código fuente principal
│   ├── gui/               # Interfaz gráfica de usuario
│   ├── data_loader.py     # Carga de datos
│   ├── data_validator.py  # Validación de datos
│   └── ...                # Otros módulos
├── data/                  # Datos de entrada
├── docs/                  # Documentación del proyecto
├── scripts/               # Scripts de ejecución
├── examples/              # Archivos de ejemplo
├── .streamlit/            # Configuración de Streamlit
├── requirements.txt       # Dependencias del proyecto
└── README.md             # Este archivo
```

## 🚀 Inicio Rápido

1. **Instalar dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Ejecutar la aplicación:**
   ```bash
   # Opción 1: Usando el script batch
   scripts\run_gui.bat
   
   # Opción 2: Directamente con Python
   streamlit run src/gui/app.py
   ```

## 📚 Documentación

Consulta la carpeta `docs/` para más información:
- **QUICK_START.md** - Guía de inicio rápido
- **README_GUI.md** - Documentación de la interfaz gráfica
- **ESTRUCTURA_PROYECTO.md** - Estructura detallada del proyecto
- **RESUMEN_IMPLEMENTACION.md** - Resumen de la implementación

## 📊 Datos de Ejemplo

Los archivos de ejemplo se encuentran en:
- `data/` - Datos de entrada para el sistema
- `examples/` - Archivos de prueba y ejemplos adicionales

## 🛠️ Desarrollo

El código fuente está organizado en módulos dentro de `src/`:
- Módulos de carga y validación de datos
- Interfaz gráfica con Streamlit
- Utilidades y configuración
