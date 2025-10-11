# -*- coding: utf-8 -*-
"""
Data Loader Module

Handles all data import operations for volumetric tests.
Separates data loading from business logic calculations.
"""

import pandas as pd
from typing import Tuple, Dict


def load_funcion_y_data(ruta: str) -> pd.DataFrame:
    """
    Load data for Y function calculation from Excel.
    
    Args:
        ruta: Path to the Excel file
        
    Returns:
        DataFrame with columns: Presión kg/cm2, Vr
    """
    return pd.read_excel(ruta, 'Funcion Y')


def load_balance_data(ruta: str) -> pd.DataFrame:
    """
    Load data for material balance calculation from Excel.
    
    Args:
        ruta: Path to the Excel file
        
    Returns:
        DataFrame with columns: Presión kg/cm2, Bo m3/m3, ρo g/cm3, γg 1, Rs m3/m3, Bg m3/m3
    """
    return pd.read_excel(ruta, 'Balance')


def load_desigualdad_data(ruta: str) -> pd.DataFrame:
    """
    Load data for inequality check from Excel.
    
    Args:
        ruta: Path to the Excel file
        
    Returns:
        DataFrame with columns: Presión kg/cm2, Bo m3/m3, Rs m3/m3, Bg m3/m3
    """
    df = pd.read_excel(ruta, 'Balance')
    return df[['Presión kg/cm2', 'Bo m3/m3', 'Rs m3/m3', 'Bg m3/m3']]


def load_densidad_data(ruta: str) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Load density data from Excel.
    
    Args:
        ruta: Path to the Excel file
        
    Returns:
        Tuple of (densidad_df, sep_df):
        - densidad_df: DataFrame with density values (columns A:B)
        - sep_df: DataFrame with separator stages data (columns D:F)
    """
    densidad_df = pd.read_excel(ruta, 'Densidad', usecols='A:B')
    sep_df = pd.read_excel(ruta, 'Densidad', usecols='D:F').set_index('etapas')
    return densidad_df, sep_df


def load_all_data(ruta: str) -> Dict[str, pd.DataFrame]:
    """
    Load all data from Excel file at once.
    
    Args:
        ruta: Path to the Excel file
        
    Returns:
        Dictionary with keys:
        - 'funcion_y': Data for Y function
        - 'balance': Data for material balance
        - 'desigualdad': Data for inequality check
        - 'densidad': Density values DataFrame
        - 'separador': Separator stages DataFrame
    """
    densidad_df, sep_df = load_densidad_data(ruta)
    
    return {
        'funcion_y': load_funcion_y_data(ruta),
        'balance': load_balance_data(ruta),
        'desigualdad': load_desigualdad_data(ruta),
        'densidad': densidad_df,
        'separador': sep_df
    }
