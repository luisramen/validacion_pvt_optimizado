# -*- coding: utf-8 -*-
"""
Data Table Component

Displays and allows editing of data tables.
"""

import streamlit as st
import pandas as pd
from gui.utils.session_state import get_data, get_all_data, is_data_available


def render_data_viewer():
    """Render data viewer with table display."""
    st.header("📋 Visualización de Datos")
    
    all_data = get_all_data()
    
    if not all_data:
        st.info("No hay datos cargados. Por favor, carga datos primero.")
        return
    
    # Sidebar for table selection
    with st.sidebar:
        st.subheader("Seleccionar Tabla")
        
        available_tables = list(all_data.keys())
        selected_table = st.selectbox(
            "Tabla",
            options=available_tables,
            format_func=lambda x: x.replace('_', ' ').title()
        )
    
    if selected_table:
        render_table_details(selected_table)


def render_table_details(table_name: str):
    """
    Render details for a specific table.
    
    Args:
        table_name: Name of the table to display
    """
    df = get_data(table_name)
    
    if df is None or df.empty:
        st.warning(f"La tabla '{table_name}' está vacía")
        return
    
    # Table header
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        st.subheader(table_name.replace('_', ' ').title())
    
    with col2:
        availability = is_data_available(table_name)
        status_color = "green" if availability else "red"
        status_text = "✓ Válido" if availability else "✗ Inválido"
        st.markdown(f"**Estado:** :{status_color}[{status_text}]")
    
    with col3:
        st.metric("Filas", len(df))
    
    # Display validation results if available
    if table_name in st.session_state.validation_results:
        render_validation_summary(table_name)
    
    # Display table
    st.dataframe(
        df,
        width='stretch',
        hide_index=False
    )
    
    # Statistics
    with st.expander("📊 Estadísticas"):
        render_table_statistics(df)


def render_validation_summary(table_name: str):
    """
    Render validation summary for a table.
    
    Args:
        table_name: Name of the table
    """
    results = st.session_state.validation_results.get(table_name, [])
    
    if not results:
        return
    
    errors = [r for r in results if r.level.value == "ERROR"]
    warnings = [r for r in results if r.level.value == "WARNING"]
    
    if errors or warnings:
        with st.expander("⚠️ Validación", expanded=bool(errors)):
            if errors:
                st.error("**Errores:**")
                for error in errors:
                    st.write(f"- {error.message}")
            
            if warnings:
                st.warning("**Advertencias:**")
                for warning in warnings:
                    st.write(f"- {warning.message}")


def render_table_statistics(df: pd.DataFrame):
    """
    Render statistics for a DataFrame.
    
    Args:
        df: DataFrame to analyze
    """
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Información General:**")
        st.write(f"- Total de filas: {len(df)}")
        st.write(f"- Total de columnas: {len(df.columns)}")
        st.write(f"- Total de celdas: {len(df) * len(df.columns)}")
        
        missing_count = df.isnull().sum().sum()
        missing_pct = (missing_count / (len(df) * len(df.columns)) * 100) if len(df) > 0 else 0
        st.write(f"- Valores faltantes: {missing_count} ({missing_pct:.2f}%)")
    
    with col2:
        st.write("**Tipos de Datos:**")
        dtype_counts = df.dtypes.value_counts()
        for dtype, count in dtype_counts.items():
            st.write(f"- {dtype}: {count} columnas")
    
    # Numeric columns statistics
    numeric_cols = df.select_dtypes(include=['number']).columns
    
    if len(numeric_cols) > 0:
        st.write("**Estadísticas Numéricas:**")
        st.dataframe(
            df[numeric_cols].describe(),
            width='stretch'
        )


def render_data_comparison():
    """Render comparison between multiple tables."""
    st.header("🔄 Comparación de Datos")
    
    all_data = get_all_data()
    
    if len(all_data) < 2:
        st.info("Se necesitan al menos 2 tablas para comparar")
        return
    
    col1, col2 = st.columns(2)
    
    with col1:
        table1 = st.selectbox(
            "Tabla 1",
            options=list(all_data.keys()),
            format_func=lambda x: x.replace('_', ' ').title()
        )
    
    with col2:
        table2 = st.selectbox(
            "Tabla 2",
            options=[k for k in all_data.keys() if k != table1],
            format_func=lambda x: x.replace('_', ' ').title()
        )
    
    if table1 and table2:
        df1 = get_data(table1)
        df2 = get_data(table2)
        
        st.subheader("Comparación")
        
        comparison_data = {
            'Métrica': ['Filas', 'Columnas', 'Valores faltantes'],
            table1: [
                len(df1),
                len(df1.columns),
                df1.isnull().sum().sum()
            ],
            table2: [
                len(df2),
                len(df2.columns),
                df2.isnull().sum().sum()
            ]
        }
        
        comparison_df = pd.DataFrame(comparison_data)
        st.dataframe(comparison_df, width='stretch', hide_index=True)
        
        # Common columns
        common_cols = set(df1.columns).intersection(set(df2.columns))
        if common_cols:
            st.write(f"**Columnas comunes:** {', '.join(common_cols)}")
