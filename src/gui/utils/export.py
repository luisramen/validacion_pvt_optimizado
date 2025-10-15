# -*- coding: utf-8 -*-
"""
Export Utilities

Handles exporting results to various formats (Excel, CSV).
"""

import pandas as pd
from io import BytesIO
from typing import Dict, Any
from datetime import datetime


def export_results_to_excel(test_results: Dict[str, Dict[str, Any]]) -> BytesIO:
    """
    Export test results to Excel file.
    
    Args:
        test_results: Dictionary of test results
        
    Returns:
        BytesIO object containing Excel file
    """
    output = BytesIO()
    
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        # Summary sheet
        summary_data = []
        for test_name, result in test_results.items():
            summary_data.append({
                'Prueba': test_name,
                'Estado': result.get('status', 'unknown'),
                'Mensaje': result.get('error', 'Completado exitosamente') if result.get('status') == 'error' else 'Completado exitosamente'
            })
        
        summary_df = pd.DataFrame(summary_data)
        summary_df.to_excel(writer, sheet_name='Resumen', index=False)
        
        # Individual test results
        for test_name, result in test_results.items():
            if result.get('status') == 'success' and 'resultado' in result:
                resultado = result['resultado']
                
                # Handle different result types
                if isinstance(resultado, pd.DataFrame):
                    sheet_name = test_name[:31]  # Excel sheet name limit
                    resultado.to_excel(writer, sheet_name=sheet_name, index=False)
                elif isinstance(resultado, dict):
                    # Convert dict to DataFrame
                    for key, value in resultado.items():
                        if isinstance(value, pd.DataFrame):
                            sheet_name = f"{test_name}_{key}"[:31]
                            value.to_excel(writer, sheet_name=sheet_name, index=False)
    
    output.seek(0)
    return output


def export_dataframe_to_csv(df: pd.DataFrame) -> str:
    """
    Export DataFrame to CSV string.
    
    Args:
        df: DataFrame to export
        
    Returns:
        CSV string
    """
    return df.to_csv(index=False)


def export_all_data_to_excel(data: Dict[str, pd.DataFrame]) -> BytesIO:
    """
    Export all input data to Excel file.
    
    Args:
        data: Dictionary of DataFrames
        
    Returns:
        BytesIO object containing Excel file
    """
    output = BytesIO()
    
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        for sheet_name, df in data.items():
            if isinstance(df, pd.DataFrame) and not df.empty:
                # Truncate sheet name if too long
                safe_sheet_name = sheet_name[:31]
                df.to_excel(writer, sheet_name=safe_sheet_name, index=False)
    
    output.seek(0)
    return output


def generate_filename(prefix: str, extension: str) -> str:
    """
    Generate filename with timestamp.
    
    Args:
        prefix: Filename prefix
        extension: File extension (without dot)
        
    Returns:
        Filename string
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{prefix}_{timestamp}.{extension}"


def create_summary_report(test_results: Dict[str, Dict[str, Any]]) -> pd.DataFrame:
    """
    Create summary report DataFrame from test results.
    
    Args:
        test_results: Dictionary of test results
        
    Returns:
        Summary DataFrame
    """
    summary_data = []
    
    for test_name, result in test_results.items():
        status = result.get('status', 'unknown')
        
        row = {
            'Prueba': test_name,
            'Estado': '✓ Exitoso' if status == 'success' else '✗ Error' if status == 'error' else '⊘ Omitido',
            'Detalles': ''
        }
        
        if status == 'error':
            row['Detalles'] = result.get('error', 'Error desconocido')
        elif status == 'skipped':
            missing = result.get('faltantes', [])
            row['Detalles'] = f"Datos faltantes: {', '.join(missing)}"
        elif status == 'success':
            row['Detalles'] = 'Completado exitosamente'
        
        summary_data.append(row)
    
    return pd.DataFrame(summary_data)
