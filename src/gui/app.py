# -*- coding: utf-8 -*-
"""
PVT Validation System - Streamlit Application

Main application file for the PVT validation GUI.
"""

import streamlit as st
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from gui.utils.session_state import initialize_session_state
from gui.components.data_input import render_data_input, render_data_summary
from gui.components.data_table import render_data_viewer
from gui.components.test_selector import render_test_selector, render_test_summary
from gui.components.results_viewer import render_results_viewer


# Page configuration
st.set_page_config(
    page_title="Sistema de Validación PVT",
    page_icon="🛢️",
    layout="wide",
    initial_sidebar_state="expanded"
)


def main():
    """Main application function."""
    
    # Initialize session state
    initialize_session_state()
    
    # Header
    st.title("🛢️ Sistema de Validación PVT")
    st.markdown("**Sistema de análisis y validación de datos PVT (Presión-Volumen-Temperatura)**")
    
    # Sidebar navigation
    with st.sidebar:
        st.header("📍 Navegación")
        
        page = st.radio(
            "Selecciona una sección:",
            options=[
                "🏠 Inicio",
                "📊 Carga de Datos",
                "📋 Visualización de Datos",
                "🧪 Ejecutar Pruebas",
                "📈 Ver Resultados"
            ],
            label_visibility="collapsed"
        )
        
        st.divider()
        
        # Quick stats
        st.subheader("📊 Estado")
        
        data_count = len(st.session_state.data)
        results_count = len(st.session_state.test_results)
        
        st.metric("Tablas Cargadas", data_count)
        st.metric("Pruebas Ejecutadas", results_count)
        
        if st.session_state.execution_status == 'completed':
            st.success("✅ Ejecución completada")
        elif st.session_state.execution_status == 'running':
            st.info("⏳ Ejecutando pruebas...")
        
        st.divider()
        
        # Reset button
        if st.button("🔄 Reiniciar Todo", use_container_width=True):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()
    
    # Main content area
    if page == "🏠 Inicio":
        render_home_page()
    
    elif page == "📊 Carga de Datos":
        render_data_input()
        st.divider()
        render_data_summary()
    
    elif page == "📋 Visualización de Datos":
        render_data_viewer()
    
    elif page == "🧪 Ejecutar Pruebas":
        render_test_selector()
        st.divider()
        render_test_summary()
    
    elif page == "📈 Ver Resultados":
        render_results_viewer()
    
    # Footer
    st.divider()
    st.caption("Sistema de Validación PVT v1.0.0 | Desarrollado para análisis de datos petrofísicos")


def render_home_page():
    """Render home page with instructions."""
    st.header("🏠 Bienvenido al Sistema de Validación PVT")
    
    st.markdown("""
    Este sistema permite validar y analizar datos de pruebas PVT (Presión-Volumen-Temperatura)
    utilizados en la industria petrolera.
    
    ### 📋 Funcionalidades Principales:
    
    1. **📊 Carga de Datos**
       - Importar datos desde archivos Excel
       - Entrada manual de datos en tablas editables
       - Validación automática de datos
    
    2. **📋 Visualización de Datos**
       - Ver y editar tablas de datos
       - Estadísticas descriptivas
       - Validación en tiempo real
    
    3. **🧪 Ejecutar Pruebas**
       - Función Y
       - Balance de Materia
       - Verificación de Desigualdad
       - Prueba de Densidad
       - Constantes de Equilibrio (AVC, LD)
       - Ajuste de Propiedades PVT
    
    4. **📈 Ver Resultados**
       - Tablas de resultados detalladas
       - Gráficos y visualizaciones
       - Exportación a Excel y CSV
    
    ### 🚀 Cómo Empezar:
    
    1. Ve a **"📊 Carga de Datos"** y carga un archivo Excel o ingresa datos manualmente
    2. Verifica tus datos en **"📋 Visualización de Datos"**
    3. Selecciona y ejecuta pruebas en **"🧪 Ejecutar Pruebas"**
    4. Revisa los resultados en **"📈 Ver Resultados"**
    
    ### 📚 Pruebas Disponibles:
    """)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        **Pruebas Volumétricas:**
        - ✓ Función Y
        - ✓ Balance de Materia
        - ✓ Desigualdad
        - ✓ Densidad
        """)
    
    with col2:
        st.markdown("""
        **Pruebas de Equilibrio:**
        - ✓ AVC (Agotamiento a Volumen Constante)
        - ✓ LD (Liberación Diferencial)
        - ✓ Ajuste de Propiedades
        """)
    
    st.divider()
    
    # Quick start guide
    with st.expander("📖 Guía Rápida de Uso"):
        st.markdown("""
        #### Formato de Datos Excel
        
        Tu archivo Excel debe contener las siguientes hojas según las pruebas que desees ejecutar:
        
        - **Funcion Y**: Columnas: `Presión kg/cm2`, `Vr`
        - **Balance**: Columnas: `Presión kg/cm2`, `Bo m3/m3`, `ρo g/cm3`, `γg 1`, `Rs m3/m3`, `Bg m3/m3`
        - **Densidad**: Columnas: `Parámetro`, `Valor` (y datos del separador)
        - **AN-LD**: Datos de liberación diferencial
        - **AV-AVC** o **GC-AVC**: Datos de agotamiento a volumen constante
        - **Ajuste**: Datos para ajuste de propiedades
        
        #### Validación de Datos
        
        El sistema valida automáticamente:
        - Valores faltantes
        - Tipos de datos correctos
        - Rangos de valores esperados
        - Duplicados
        
        #### Interpretación de Resultados
        
        - ✅ **Verde**: Prueba exitosa
        - ⚠️ **Amarillo**: Advertencias (revisar)
        - ❌ **Rojo**: Error en la prueba
        """)
    
    # Sample data info
    with st.expander("💡 Datos de Ejemplo"):
        st.info("""
        Puedes encontrar archivos de ejemplo en la carpeta `data/` del proyecto:
        - `datosv1 ejemplo.xlsx`
        - `datosv2 ejemplo.xlsx`
        
        Estos archivos contienen datos de muestra para todas las pruebas disponibles.
        """)


if __name__ == "__main__":
    main()
