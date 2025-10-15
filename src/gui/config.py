# -*- coding: utf-8 -*-
"""
Configuration file for GUI

Defines data schemas, test configurations, and UI settings.
"""

from typing import Dict, List, Tuple, Optional

# Data schemas - defines expected columns for each data type
DATA_SCHEMAS: Dict[str, List[str]] = {
    'funcion_y': ['Presión kg/cm2', 'Vr'],
    'balance': ['Presión kg/cm2', 'Bo m3/m3', 'ρo g/cm3', 'γg 1', 'Rs m3/m3', 'Bg m3/m3'],
    'desigualdad': ['Presión kg/cm2', 'Bo m3/m3', 'Rs m3/m3', 'Bg m3/m3'],
    'densidad': ['Parámetro', 'Valor'],
    'separador': ['etapas', 'Gravedad especifica', 'Rs'],
}

# Data type descriptions
DATA_DESCRIPTIONS: Dict[str, str] = {
    'funcion_y': 'Datos para el cálculo de la función Y',
    'balance': 'Datos para balance de materia',
    'desigualdad': 'Datos para verificación de desigualdad',
    'densidad': 'Datos de densidad del aceite',
    'separador': 'Datos del separador',
    'datos_yac_cvd': 'Datos del yacimiento CVD',
    'fluido_original_cvd': 'Composición del fluido original CVD',
    'gas_etapas_cvd': 'Composición del gas en etapas CVD',
    'aceite_residual_cvd': 'Composición del aceite residual CVD',
    'exp_cvd': 'Datos del experimento CVD',
    'masa_c7_gas_cvd': 'Masa C7+ en gas CVD',
    'datos_yac_dl': 'Datos del yacimiento DL',
    'fluido_original_dl': 'Composición del fluido original DL',
    'gas_etapas_dl': 'Composición del gas en etapas DL',
    'aceite_residual_dl': 'Composición del aceite residual DL',
    'exp_dl': 'Datos del experimento DL',
    'masa_c7_gas_dl': 'Masa C7+ en gas DL',
    'datos_separador': 'Datos del separador para ajuste',
    'datos_liberacion': 'Datos de liberación para ajuste',
    'datos_presion': 'Datos de presión para ajuste',
}

# Column configurations for data editor
COLUMN_CONFIGS: Dict[str, Dict[str, Dict]] = {
    'funcion_y': {
        'Presión kg/cm2': {
            'type': 'number',
            'min_value': 0,
            'max_value': 2000,
            'format': '%.2f',
            'help': 'Presión en kg/cm²'
        },
        'Vr': {
            'type': 'number',
            'min_value': 0,
            'format': '%.4f',
            'help': 'Volumen relativo'
        }
    },
    'balance': {
        'Presión kg/cm2': {
            'type': 'number',
            'min_value': 0,
            'max_value': 2000,
            'format': '%.2f'
        },
        'Bo m3/m3': {
            'type': 'number',
            'min_value': 1.0,
            'max_value': 3.0,
            'format': '%.4f'
        },
        'ρo g/cm3': {
            'type': 'number',
            'min_value': 0.5,
            'max_value': 1.5,
            'format': '%.4f'
        },
        'γg 1': {
            'type': 'number',
            'min_value': 0.5,
            'max_value': 2.0,
            'format': '%.4f'
        },
        'Rs m3/m3': {
            'type': 'number',
            'min_value': 0,
            'max_value': 3000,
            'format': '%.2f'
        },
        'Bg m3/m3': {
            'type': 'number',
            'min_value': 0,
            'format': '%.6f'
        }
    }
}

# Test categories for organization
TEST_CATEGORIES: Dict[str, List[str]] = {
    'Pruebas Volumétricas': ['Función Y', 'Balance', 'Desigualdad', 'Densidad'],
    'Pruebas de Equilibrio': ['AVC', 'LD'],
    'Ajustes': ['Ajuste']
}

# UI color scheme
COLORS: Dict[str, str] = {
    'success': '#00C853',
    'warning': '#FFB300',
    'error': '#D32F2F',
    'info': '#1976D2',
    'primary': '#FF4B4B',
    'secondary': '#F0F2F6'
}

# Status icons
STATUS_ICONS: Dict[str, str] = {
    'success': '✅',
    'error': '❌',
    'warning': '⚠️',
    'info': 'ℹ️',
    'available': '✓',
    'unavailable': '✗',
    'skipped': '⊘',
    'running': '⏳'
}

# File upload settings
UPLOAD_SETTINGS: Dict[str, any] = {
    'max_file_size': 200,  # MB
    'allowed_extensions': ['xlsx', 'xls'],
    'encoding': 'utf-8'
}

# Export settings
EXPORT_SETTINGS: Dict[str, any] = {
    'excel_engine': 'openpyxl',
    'csv_separator': ',',
    'decimal_separator': '.',
    'date_format': '%Y-%m-%d %H:%M:%S'
}

# Validation thresholds
VALIDATION_THRESHOLDS: Dict[str, float] = {
    'missing_values_error': 0.5,  # 50% missing values triggers error
    'missing_values_warning': 0.1,  # 10% missing values triggers warning
    'duplicate_warning': 0.05  # 5% duplicates triggers warning
}

# Plot settings
PLOT_SETTINGS: Dict[str, any] = {
    'figure_size': (10, 6),
    'dpi': 100,
    'style': 'default',
    'grid': True,
    'grid_alpha': 0.3,
    'line_width': 2,
    'marker_size': 8
}

# Help texts
HELP_TEXTS: Dict[str, str] = {
    'excel_upload': 'Carga un archivo Excel (.xlsx) con las hojas de datos requeridas para las pruebas PVT',
    'manual_input': 'Ingresa datos manualmente en tablas editables. Puedes agregar o eliminar filas según necesites',
    'test_selection': 'Selecciona las pruebas que deseas ejecutar. Solo estarán disponibles las pruebas con datos completos',
    'results_export': 'Exporta los resultados a Excel o CSV para análisis posterior',
    'data_validation': 'El sistema valida automáticamente la integridad y calidad de los datos cargados'
}

# Default values for new rows
DEFAULT_VALUES: Dict[str, Dict[str, any]] = {
    'funcion_y': {
        'Presión kg/cm2': 0.0,
        'Vr': 1.0
    },
    'balance': {
        'Presión kg/cm2': 0.0,
        'Bo m3/m3': 1.0,
        'ρo g/cm3': 0.85,
        'γg 1': 0.8,
        'Rs m3/m3': 0.0,
        'Bg m3/m3': 0.0
    }
}
