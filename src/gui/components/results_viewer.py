# -*- coding: utf-8 -*-
"""
Results Viewer Component

Displays test results with tables and visualizations.
"""

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from gui.utils.session_state import get_all_test_results
from gui.utils.export import (
    export_results_to_excel,
    export_dataframe_to_csv,
    generate_filename,
    create_summary_report
)


def render_results_viewer():
    """Render results viewer interface."""
    st.header("📈 Resultados")
    
    test_results = get_all_test_results()
    
    if not test_results:
        st.info("No hay resultados disponibles. Ejecuta algunas pruebas primero.")
        return
    
    # Summary section
    render_results_summary(test_results)
    
    st.divider()
    
    # Export buttons
    render_export_buttons(test_results)
    
    st.divider()
    
    # Detailed results in tabs
    render_detailed_results(test_results)


def render_results_summary(test_results: dict):
    """
    Render summary of test results.
    
    Args:
        test_results: Dictionary of test results
    """
    st.subheader("📊 Resumen de Ejecución")
    
    col1, col2, col3, col4 = st.columns(4)
    
    total = len(test_results)
    successful = sum(1 for r in test_results.values() if r.get('status') == 'success')
    errors = sum(1 for r in test_results.values() if r.get('status') == 'error')
    skipped = sum(1 for r in test_results.values() if r.get('status') == 'skipped')
    
    with col1:
        st.metric("Total de Pruebas", total)
    
    with col2:
        st.metric("Exitosas", successful, delta=None, delta_color="normal")
    
    with col3:
        st.metric("Con Errores", errors, delta=None, delta_color="inverse")
    
    with col4:
        st.metric("Omitidas", skipped, delta=None, delta_color="off")
    
    # Detailed summary table
    summary_df = create_summary_report(test_results)
    st.dataframe(summary_df, width='stretch', hide_index=True)


def render_export_buttons(test_results: dict):
    """
    Render export buttons.
    
    Args:
        test_results: Dictionary of test results
    """
    st.subheader("💾 Exportar Resultados")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # Export all results to Excel
        excel_data = export_results_to_excel(test_results)
        st.download_button(
            label="📥 Descargar Excel",
            data=excel_data,
            file_name=generate_filename("resultados_pvt", "xlsx"),
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            width='stretch'
        )
    
    with col2:
        # Export summary to CSV
        summary_df = create_summary_report(test_results)
        csv_data = export_dataframe_to_csv(summary_df)
        st.download_button(
            label="📥 Descargar CSV",
            data=csv_data,
            file_name=generate_filename("resumen_pvt", "csv"),
            mime="text/csv",
            width='stretch'
        )


def render_detailed_results(test_results: dict):
    """
    Render detailed results in tabs.
    
    Args:
        test_results: Dictionary of test results
    """
    st.subheader("📋 Resultados Detallados")
    
    # Create tabs for each test
    test_names = list(test_results.keys())
    
    if len(test_names) == 0:
        return
    
    tabs = st.tabs(test_names)
    
    for tab, test_name in zip(tabs, test_names):
        with tab:
            render_test_result(test_name, test_results[test_name])


def render_test_result(test_name: str, result: dict):
    """
    Render individual test result.
    
    Args:
        test_name: Name of the test
        result: Test result dictionary
    """
    status = result.get('status', 'unknown')
    
    # Status indicator
    if status == 'success':
        st.success(f"✅ {test_name} - Completado exitosamente")
    elif status == 'error':
        st.error(f"❌ {test_name} - Error")
        st.write(f"**Error:** {result.get('error', 'Error desconocido')}")
        return
    elif status == 'skipped':
        st.warning(f"⊘ {test_name} - Omitido")
        missing = result.get('faltantes', [])
        st.write(f"**Datos faltantes:** {', '.join(missing)}")
        return
    
    # Display result
    resultado = result.get('resultado')
    
    if resultado is None:
        st.info("No hay datos de resultado disponibles")
        return
    
    # Handle DataFrame results
    if isinstance(resultado, pd.DataFrame):
        render_dataframe_result(test_name, resultado)
    
    # Handle dictionary results
    elif isinstance(resultado, dict):
        render_dict_result(test_name, resultado)
    
    # Handle other types
    else:
        st.write(resultado)


def render_dataframe_result(test_name: str, df: pd.DataFrame):
    """
    Render DataFrame result with visualizations.
    
    Args:
        test_name: Name of the test
        df: Result DataFrame
    """
    # Display table
    st.write("**Tabla de Resultados:**")
    st.dataframe(df, width='stretch')
    
    # Download button for this specific result
    csv_data = export_dataframe_to_csv(df)
    st.download_button(
        label=f"💾 Descargar {test_name}",
        data=csv_data,
        file_name=generate_filename(f"{test_name.lower().replace(' ', '_')}", "csv"),
        mime="text/csv"
    )
    
    # Visualizations based on test type
    if test_name == 'Función Y':
        render_funcion_y_plot(df)
    elif test_name == 'Balance':
        render_balance_plot(df)
    elif test_name == 'Desigualdad':
        render_desigualdad_plot(df)


def render_dict_result(test_name: str, result_dict: dict):
    """
    Render dictionary result.
    
    Args:
        test_name: Name of the test
        result_dict: Result dictionary
    """
    for key, value in result_dict.items():
        st.write(f"**{key}:**")
        
        if isinstance(value, pd.DataFrame):
            st.dataframe(value, width='stretch')
        else:
            st.write(value)


def render_funcion_y_plot(df: pd.DataFrame):
    """
    Render plot for Función Y results.
    
    Args:
        df: Result DataFrame
    """
    if 'Presión kg/cm2' in df.columns and 'funcion Y' in df.columns:
        with st.expander("📊 Gráfico: Presión vs Función Y"):
            fig, ax = plt.subplots(figsize=(10, 6))
            ax.plot(df['Presión kg/cm2'], df['funcion Y'], marker='o', linestyle='-', linewidth=2)
            ax.set_xlabel('Presión (kg/cm²)', fontsize=12)
            ax.set_ylabel('Función Y', fontsize=12)
            ax.set_title('Función Y vs Presión', fontsize=14, fontweight='bold')
            ax.grid(True, alpha=0.3)
            st.pyplot(fig)
            plt.close()


def render_balance_plot(df: pd.DataFrame):
    """
    Render plot for Balance results.
    
    Args:
        df: Result DataFrame
    """
    if 'Presión kg/cm2' in df.columns and 'error %' in df.columns:
        with st.expander("📊 Gráfico: Error vs Presión"):
            fig, ax = plt.subplots(figsize=(10, 6))
            ax.plot(df['Presión kg/cm2'], df['error %'], marker='s', linestyle='-', 
                   linewidth=2, color='red', label='Error %')
            ax.axhline(y=0, color='black', linestyle='--', alpha=0.5)
            ax.set_xlabel('Presión (kg/cm²)', fontsize=12)
            ax.set_ylabel('Error (%)', fontsize=12)
            ax.set_title('Error Porcentual vs Presión', fontsize=14, fontweight='bold')
            ax.grid(True, alpha=0.3)
            ax.legend()
            st.pyplot(fig)
            plt.close()
    
    if 'Rs m3/m3' in df.columns and 'Rscalc' in df.columns:
        with st.expander("📊 Gráfico: Rs Medido vs Calculado"):
            fig, ax = plt.subplots(figsize=(10, 6))
            ax.plot(df['Presión kg/cm2'], df['Rs m3/m3'], marker='o', 
                   linestyle='-', linewidth=2, label='Rs Medido')
            ax.plot(df['Presión kg/cm2'], df['Rscalc'], marker='s', 
                   linestyle='--', linewidth=2, label='Rs Calculado')
            ax.set_xlabel('Presión (kg/cm²)', fontsize=12)
            ax.set_ylabel('Rs (m³/m³)', fontsize=12)
            ax.set_title('Rs Medido vs Calculado', fontsize=14, fontweight='bold')
            ax.grid(True, alpha=0.3)
            ax.legend()
            st.pyplot(fig)
            plt.close()


def render_desigualdad_plot(df: pd.DataFrame):
    """
    Render plot for Desigualdad results.
    
    Args:
        df: Result DataFrame
    """
    if 'Presión kg/cm2' in df.columns and 'bo/P' in df.columns and 'Bg*Rs/P' in df.columns:
        with st.expander("📊 Gráfico: Verificación de Desigualdad"):
            fig, ax = plt.subplots(figsize=(10, 6))
            ax.plot(df['Presión kg/cm2'], df['bo/P'], marker='o', 
                   linestyle='-', linewidth=2, label='bo/P')
            ax.plot(df['Presión kg/cm2'], df['Bg*Rs/P'], marker='s', 
                   linestyle='-', linewidth=2, label='Bg*Rs/P')
            ax.set_xlabel('Presión (kg/cm²)', fontsize=12)
            ax.set_ylabel('Valor', fontsize=12)
            ax.set_title('Verificación de Desigualdad', fontsize=14, fontweight='bold')
            ax.grid(True, alpha=0.3)
            ax.legend()
            st.pyplot(fig)
            plt.close()
