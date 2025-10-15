# -*- coding: utf-8 -*-
"""
Data Input Component

Handles data loading from Excel files and manual input.
"""

import streamlit as st
import pandas as pd
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent.parent))

from data_loader import load_all_data
from data_validator import DataFrameValidator
from gui.utils.session_state import (
    set_data, set_data_availability, clear_data, clear_test_results
)


def render_data_input():
    """Render the data input section."""
    st.header("📊 Carga de Datos")
    
    # Input mode selection
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("📁 Cargar desde Excel", width='stretch', type="primary"):
            st.session_state.input_mode = 'excel'
            clear_test_results()
    
    with col2:
        if st.button("✏️ Entrada Manual", width='stretch'):
            st.session_state.input_mode = 'manual'
            clear_test_results()
    
    st.divider()
    
    # Render appropriate input method
    if st.session_state.input_mode == 'excel':
        render_excel_upload()
    elif st.session_state.input_mode == 'manual':
        render_manual_input()
    else:
        st.info("👆 Selecciona un método de entrada de datos")


def render_excel_upload():
    """Render Excel file upload interface."""
    st.subheader("Cargar Archivo Excel")
    
    uploaded_file = st.file_uploader(
        "Selecciona un archivo Excel (.xlsx)",
        type=['xlsx'],
        help="Carga un archivo Excel con las hojas de datos requeridas"
    )
    
    if uploaded_file is not None:
        try:
            with st.spinner("Cargando datos del archivo..."):
                # Save uploaded file temporarily
                temp_path = f"temp_{uploaded_file.name}"
                with open(temp_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())
                
                # Load all data
                data = load_all_data(temp_path)
                
                # Process and validate data
                process_loaded_data(data)
                
                st.session_state.file_uploaded = True
                st.success("✅ Archivo cargado exitosamente")
                
                # Clean up temp file
                Path(temp_path).unlink(missing_ok=True)
                
        except Exception as e:
            st.error(f"❌ Error al cargar el archivo: {str(e)}")
            st.exception(e)


def process_loaded_data(data: dict):
    """
    Process and validate loaded data.
    
    Args:
        data: Dictionary of loaded data
    """
    # Flatten nested dictionaries
    flat_data = {}
    
    for key, value in data.items():
        if isinstance(value, pd.DataFrame):
            flat_data[key] = value
        elif isinstance(value, dict):
            for sub_key, sub_value in value.items():
                if isinstance(sub_value, pd.DataFrame):
                    flat_data[sub_key] = sub_value
    
    # Validate and store each DataFrame
    for name, df in flat_data.items():
        validator = DataFrameValidator(df, name)
        is_valid = validator.validate_not_empty()
        
        set_data(name, df)
        set_data_availability(name, is_valid)
        
        # Store validation results
        if name not in st.session_state.validation_results:
            st.session_state.validation_results[name] = []
        st.session_state.validation_results[name] = validator.results


def render_manual_input():
    """Render manual data input interface."""
    st.subheader("Entrada Manual de Datos")
    
    # Data type selector
    data_types = {
        'Función Y': ['Presión kg/cm2', 'Vr'],
        'Balance': ['Presión kg/cm2', 'Bo m3/m3', 'ρo g/cm3', 'γg 1', 'Rs m3/m3', 'Bg m3/m3'],
        'Desigualdad': ['Presión kg/cm2', 'Bo m3/m3', 'Rs m3/m3', 'Bg m3/m3'],
        'Densidad': ['Parámetro', 'Valor'],
        'Separador': ['etapas', 'Gravedad especifica', 'Rs']
    }
    
    selected_type = st.selectbox(
        "Selecciona el tipo de datos",
        options=list(data_types.keys()),
        help="Elige qué tipo de datos deseas ingresar"
    )
    
    st.info(f"📝 Columnas requeridas: {', '.join(data_types[selected_type])}")
    
    # Get or create DataFrame for this type
    data_key = selected_type.lower().replace(' ', '_')
    existing_df = st.session_state.data.get(data_key)
    
    if existing_df is None:
        # Create empty DataFrame with required columns
        existing_df = pd.DataFrame(columns=data_types[selected_type])
        # Add one empty row
        existing_df.loc[0] = [None] * len(data_types[selected_type])
    
    # Editable data table
    st.write("**Tabla de Datos:**")
    edited_df = st.data_editor(
        existing_df,
        num_rows="dynamic",
        width='stretch',
        hide_index=False,
        key=f"editor_{data_key}"
    )
    
    # Save button
    col1, col2, col3 = st.columns([1, 1, 2])
    
    with col1:
        if st.button("💾 Guardar", width='stretch'):
            # Remove completely empty rows
            edited_df = edited_df.dropna(how='all')
            
            if not edited_df.empty:
                # Validate
                validator = DataFrameValidator(edited_df, selected_type)
                is_valid = validator.validate_not_empty()
                
                # Store data
                set_data(data_key, edited_df)
                set_data_availability(data_key, is_valid)
                
                st.success(f"✅ Datos de '{selected_type}' guardados")
                st.rerun()
            else:
                st.warning("⚠️ No hay datos para guardar")
    
    with col2:
        if st.button("🗑️ Limpiar", width='stretch'):
            if data_key in st.session_state.data:
                del st.session_state.data[data_key]
                set_data_availability(data_key, False)
                st.success(f"🗑️ Datos de '{selected_type}' eliminados")
                st.rerun()


def render_data_summary():
    """Render summary of loaded data."""
    if not st.session_state.data:
        return
    
    st.subheader("📋 Resumen de Datos Cargados")
    
    summary_data = []
    for name, df in st.session_state.data.items():
        is_available = st.session_state.data_availability.get(name, False)
        
        summary_data.append({
            'Datos': name,
            'Estado': '✓ Disponible' if is_available else '✗ No disponible',
            'Filas': len(df) if isinstance(df, pd.DataFrame) else 0,
            'Columnas': len(df.columns) if isinstance(df, pd.DataFrame) else 0
        })
    
    summary_df = pd.DataFrame(summary_data)
    st.dataframe(summary_df, width='stretch', hide_index=True)
