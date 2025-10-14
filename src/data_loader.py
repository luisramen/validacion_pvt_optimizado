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
    return {
        'densidad':densidad_df, 
        'separador': sep_df
    }


def load_dl_data(ruta: str) -> Dict[str, pd.DataFrame]:
    """
    Load data for dl experiment (AN-LD sheet).
    
    Args:
        ruta: Path to the Excel file
        
    Returns:
        Dictionary with keys:
        - 'datos_yac': General data and accumulation values
        - 'fluido_original': Original fluid composition
        - 'gas_etapas': Gas composition at different stages
        - 'aceite_residual': Residual oil composition
        - 'exp_liberacion': Liberation experiment data
        - 'masa_c7_gas': C7+ mass in gas data
    """
    datos_yac = pd.read_excel(ruta, 'AN-LD', usecols='A,B')
    fluido_original = pd.read_excel(ruta, 'AN-LD', usecols='D:F')
    gas_etapas = pd.read_excel(ruta, 'AN-LD', usecols='H:O')
    aceite_residual = pd.read_excel(ruta, 'AN-LD', usecols='Q,R', na_filter=True)
    exp_liberacion = pd.read_excel(ruta, 'AN-LD', usecols='T:V')
    masa_c7_gas = pd.read_excel(ruta, 'AN-LD', usecols='X:Z')
    
    # Clean data
    datos_yac.dropna(inplace=True)
    exp_liberacion.dropna(inplace=True)
    gas_etapas.dropna(axis=1, how='all', inplace=True)
    masa_c7_gas.dropna(inplace=True)
    gas_etapas.set_index('Componentes', inplace=True)
    
    return {
        'datos_yac': datos_yac,
        'fluido_original': fluido_original,
        'gas_etapas': gas_etapas,
        'aceite_residual': aceite_residual,
        'exp_liberacion': exp_liberacion,
        'masa_c7_gas': masa_c7_gas
    }


def load_cvd_data(ruta: str, tipo_hc: str) -> Dict[str, pd.DataFrame]:
    """
    Load data for CVD (Constant Volume Depletion) experiment.
    
    Args:
        ruta: Path to the Excel file
        tipo_hc: Type of hydrocarbon ('Aceite volátil' or 'Gas y condensado')
        
    Returns:
        Dictionary with keys:
        - 'datos_yac': General data and accumulation values
        - 'fluido_original': Original fluid composition
        - 'gas_etapas': Gas composition at different stages
        - 'aceite_residual': Residual oil composition
        - 'exp_cvd': CVD experiment data
        - 'masa_c7_gas': C7+ mass in gas data
    """
    # Select sheet based on hydrocarbon type
    sheet_name = 'AV-AVC' if tipo_hc == 'Aceite volátil' else 'GC-AVC'
    
    datos_yac = pd.read_excel(ruta, sheet_name, usecols='A,B')
    fluido_original = pd.read_excel(ruta, sheet_name, usecols='D:F')
    gas_etapas = pd.read_excel(ruta, sheet_name, usecols='H:N')
    aceite_residual = pd.read_excel(ruta, sheet_name, usecols='P,Q', na_filter=True)
    exp_cvd = pd.read_excel(ruta, sheet_name, usecols='S:W')
    masa_c7_gas = pd.read_excel(ruta, sheet_name, usecols='Y')
    
    # Clean data
    datos_yac.dropna(inplace=True)
    exp_cvd.dropna(inplace=True)
    masa_c7_gas.dropna(inplace=True)
    
    return {
        'datos_yac': datos_yac,
        'fluido_original': fluido_original,
        'gas_etapas': gas_etapas,
        'aceite_residual': aceite_residual,
        'exp_cvd': exp_cvd,
        'masa_c7_gas': masa_c7_gas
    }


def load_ajuste_data(ruta: str) -> Dict[str, pd.DataFrame]:
    """
    Load data for PVT property adjustments from Excel (Ajuste sheet).
    
    Args:
        ruta: Path to the Excel file
        
    Returns:
        Dictionary with keys:
        - 'datos_separador': Separator data (columns A:B, first 2 rows)
        - 'datos_liberacion': Liberation data (columns D:E, first 4 rows)
        - 'datos_presion': Pressure data (columns G:I)
    """
    datos_separador = pd.read_excel(ruta, 'Ajuste', usecols='A:B', nrows=2)
    datos_liberacion = pd.read_excel(ruta, 'Ajuste', usecols='D:E', nrows=4)
    datos_presion = pd.read_excel(ruta, 'Ajuste', usecols='G:I')
    
    return {
        'datos_separador': datos_separador,
        'datos_liberacion': datos_liberacion,
        'datos_presion': datos_presion
    }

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
        - 'dl': dl DataFrame
        - 'cvd': Data for cvd experiment
        - 'ajuste': Data for PVT property adjustments
    """
    #densidad_df, sep_df = load_densidad_data(ruta)
    
    return {
        'funcion_y': load_funcion_y_data(ruta),
        'balance': load_balance_data(ruta),
        'desigualdad': load_desigualdad_data(ruta),
        'densidad': load_densidad_data(ruta),
        'ld': load_dl_data(ruta),
        'cvd': load_cvd_data(ruta, tipo_hc=None),
        'ajuste': load_ajuste_data(ruta)
    }