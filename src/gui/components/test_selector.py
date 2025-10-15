# -*- coding: utf-8 -*-
"""
Test Selector Component

Allows users to select and execute PVT tests.
"""

import streamlit as st
import sys
from pathlib import Path
from typing import Dict, List

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent.parent))

from pruebas_volumetricas import y_function, material_balance, inequality_check, density_test
from const_eqavc_refactored import calculate_complete_cvd_equilibrium_constants
from const_eqld_refactored import calculate_complete_equilibrium_constants
from ajuste_rsbo import adjust_pvt_properties
from gui.utils.session_state import (
    get_data, is_data_available, set_test_result, clear_test_results
)


# Test registry
REGISTERED_TESTS = [
    {
        'nombre': 'Función Y',
        'descripcion': 'Calcula la función Y a partir de datos de presión',
        'dataframes_requeridos': ['funcion_y'],
        'funcion': y_function,
        'requiere_dict': False
    },
    {
        'nombre': 'Balance',
        'descripcion': 'Balance de materia y cálculo de errores',
        'dataframes_requeridos': ['balance'],
        'funcion': material_balance,
        'requiere_dict': False
    },
    {
        'nombre': 'Desigualdad',
        'descripcion': 'Verificación de condiciones de desigualdad',
        'dataframes_requeridos': ['desigualdad'],
        'funcion': inequality_check,
        'requiere_dict': False
    },
    {
        'nombre': 'Densidad',
        'descripcion': 'Prueba de densidad del aceite',
        'dataframes_requeridos': ['densidad', 'separador'],
        'funcion': density_test,
        'requiere_dict': True
    },
    {
        'nombre': 'AVC',
        'descripcion': 'Constantes de equilibrio AVC',
        'dataframes_requeridos': ['datos_yac_cvd', 'fluido_original_cvd', 'gas_etapas_cvd', 
                                  'aceite_residual_cvd', 'exp_cvd', 'masa_c7_gas_cvd'],
        'funcion': calculate_complete_cvd_equilibrium_constants,
        'requiere_dict': True
    },
    {
        'nombre': 'LD',
        'descripcion': 'Constantes de equilibrio LD',
        'dataframes_requeridos': ['datos_yac_dl', 'fluido_original_dl', 'gas_etapas_dl',
                                  'aceite_residual_dl', 'exp_dl', 'masa_c7_gas_dl'],
        'funcion': calculate_complete_equilibrium_constants,
        'requiere_dict': True
    },
    {
        'nombre': 'Ajuste',
        'descripcion': 'Ajuste de propiedades PVT',
        'dataframes_requeridos': ['datos_separador', 'datos_liberacion', 'datos_presion'],
        'funcion': adjust_pvt_properties,
        'requiere_dict': True
    }
]


def render_test_selector():
    """Render test selection interface."""
    st.header("🧪 Selección de Pruebas")
    
    # Check if data is loaded
    if not st.session_state.data:
        st.warning("⚠️ No hay datos cargados. Por favor, carga datos primero.")
        return
    
    st.write("Selecciona las pruebas que deseas ejecutar:")
    
    # Display tests with checkboxes
    selected_tests = []
    
    for test in REGISTERED_TESTS:
        test_name = test['nombre']
        description = test['descripcion']
        required_dfs = test['dataframes_requeridos']
        
        # Check if all required data is available
        can_execute = all(is_data_available(df) for df in required_dfs)
        missing_data = [df for df in required_dfs if not is_data_available(df)]
        
        # Create expander for each test
        with st.expander(f"{'✓' if can_execute else '✗'} {test_name}", expanded=False):
            st.write(f"**Descripción:** {description}")
            st.write(f"**Datos requeridos:** {len(required_dfs)}")
            
            if can_execute:
                st.success("✅ Todos los datos requeridos están disponibles")
                if st.checkbox(f"Ejecutar {test_name}", key=f"test_{test_name}"):
                    selected_tests.append(test)
            else:
                st.error(f"❌ Datos faltantes: {', '.join(missing_data)}")
                st.checkbox(
                    f"Ejecutar {test_name}",
                    key=f"test_{test_name}",
                    disabled=True,
                    help="No se puede ejecutar: faltan datos requeridos"
                )
    
    st.divider()
    
    # Execution controls
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        st.write(f"**Pruebas seleccionadas:** {len(selected_tests)}")
    
    with col2:
        if st.button("🗑️ Limpiar Resultados", width='stretch'):
            clear_test_results()
            st.success("Resultados limpiados")
            st.rerun()
    
    with col3:
        if st.button(
            "▶️ Ejecutar Pruebas",
            type="primary",
            width='stretch',
            disabled=len(selected_tests) == 0
        ):
            execute_tests(selected_tests)


def execute_tests(selected_tests: List[Dict]):
    """
    Execute selected tests.
    
    Args:
        selected_tests: List of test configurations
    """
    st.session_state.execution_status = 'running'
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    total_tests = len(selected_tests)
    
    for idx, test in enumerate(selected_tests):
        test_name = test['nombre']
        required_dfs = test['dataframes_requeridos']
        function = test['funcion']
        requires_dict = test.get('requiere_dict', False)
        
        status_text.text(f"Ejecutando: {test_name}...")
        
        try:
            if requires_dict:
                # Prepare dictionary with required DataFrames
                test_data = {df_name: get_data(df_name) for df_name in required_dfs}
                result = function(test_data)
            else:
                # Pass individual DataFrames as arguments
                dfs = [get_data(df_name) for df_name in required_dfs]
                result = function(*dfs)
            
            set_test_result(test_name, {
                'status': 'success',
                'resultado': result
            })
            
        except Exception as e:
            set_test_result(test_name, {
                'status': 'error',
                'error': str(e)
            })
        
        # Update progress
        progress_bar.progress((idx + 1) / total_tests)
    
    status_text.empty()
    progress_bar.empty()
    
    st.session_state.execution_status = 'completed'
    st.success(f"✅ {total_tests} prueba(s) ejecutada(s)")
    st.rerun()


def render_test_summary():
    """Render summary of available tests."""
    st.subheader("📊 Resumen de Pruebas")
    
    summary_data = []
    
    for test in REGISTERED_TESTS:
        test_name = test['nombre']
        required_dfs = test['dataframes_requeridos']
        can_execute = all(is_data_available(df) for df in required_dfs)
        
        summary_data.append({
            'Prueba': test_name,
            'Estado': '✓ Disponible' if can_execute else '✗ No disponible',
            'Datos Requeridos': len(required_dfs)
        })
    
    summary_df = pd.DataFrame(summary_data)
    st.dataframe(summary_df, width='stretch', hide_index=True)


# Import pandas for summary
import pandas as pd
