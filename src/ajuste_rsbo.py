# -*- coding: utf-8 -*-
"""
PVT Property Adjustment Calculator

Adjusts Rs (solution gas-oil ratio) and Bo (oil formation volume factor)
based on separator conditions and differential liberation data.
"""

import pandas as pd
from typing import Dict, Tuple


def separate_by_saturation_pressure(
    pressure_data: pd.DataFrame,
    saturation_pressure: float
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Separate pressure data into above and below saturation pressure.
    
    Args:
        pressure_data: Pressure data with P, Bo, Rs columns
        saturation_pressure: Saturation pressure value
        
    Returns:
        Tuple of (above_pb_data, below_pb_data)
    """
    above_pb_data = pressure_data.loc[
        pressure_data['P (a) kg/cm2'] > saturation_pressure
    ].copy()
    
    below_pb_data = pressure_data.loc[
        pressure_data['P (a) kg/cm2'] <= saturation_pressure
    ].copy()
    
    return above_pb_data, below_pb_data


def adjust_bo_above_pb(
    above_pb_data: pd.DataFrame,
    bo_sep: float,
    bo_lib: float
) -> pd.DataFrame:
    """
    Adjust Bo for pressures above saturation pressure.
    
    Args:
        above_pb_data: Data for pressures above saturation
        bo_sep: Bo value from separator
        bo_lib: Bo value from liberation
        
    Returns:
        DataFrame with adjusted Bo column
    """
    adjustment_factor = bo_sep / bo_lib
    above_pb_data['Bo ajustado m3/m3'] = above_pb_data['Bo m3/m3'] * adjustment_factor
    return above_pb_data


def adjust_properties_below_pb(
    below_pb_data: pd.DataFrame,
    separator_data: pd.DataFrame,
    liberation_data: pd.DataFrame
) -> pd.DataFrame:
    """
    Adjust Bo and Rs for pressures below saturation pressure.
    
    Args:
        below_pb_data: Data for pressures below saturation
        separator_data: Separator data
        liberation_data: Liberation data
        
    Returns:
        DataFrame with adjusted Bo and Rs columns
    """
    bo_sep = separator_data.at[1, 'Valor']
    bo_lib_sat = liberation_data.at[1, 'Valor.1']
    bo_lib_res = liberation_data.at[2, 'Valor.1']
    rs_sep = separator_data.at[0, 'Valor']
    rs_lib = liberation_data.at[0, 'Valor.1']
    
    # Calculate adjustment factor for Bo interpolation
    factor_bo = (bo_lib_res - bo_sep) / (bo_lib_sat - bo_lib_res)
    
    # Adjust Bo using interpolation formula
    below_pb_data['Bo ajustado m3/m3'] = (
        bo_sep + (bo_lib_sat - below_pb_data['Bo m3/m3']) * factor_bo
    )
    
    # Adjust Rs using separator/liberation ratio
    below_pb_data['Rs ajustado m3/m3'] = (
        below_pb_data['Rs m3/m3'] * (rs_sep / rs_lib)
    )
    
    return below_pb_data


def adjust_rs_above_pb(
    above_pb_data: pd.DataFrame,
    below_pb_data: pd.DataFrame
) -> pd.DataFrame:
    """
    Assign Rs value from saturation point to all above saturation data.
    
    Args:
        above_pb_data: Data for pressures above saturation
        below_pb_data: Data for pressures below saturation
        
    Returns:
        DataFrame with Rs values assigned
    """
    # Get Rs at saturation pressure (first point in below saturation data)
    saturation_rs = below_pb_data['Rs ajustado m3/m3'].iloc[0]
    above_pb_data['Rs ajustado m3/m3'] = saturation_rs
    return above_pb_data


def adjust_pvt_properties(data: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """
    Adjust PVT properties (Rs and Bo) based on separator and liberation data.
    
    Args:
        data: Dictionary with loaded data from load_ajuste_data()
            - 'datos_separador': Separator data
            - 'datos_liberacion': Liberation data
            - 'datos_presion': Pressure data
            
    Returns:
        DataFrame with adjusted Rs and Bo properties
    """
    # Extract data
    separator_data = data['datos_separador']
    liberation_data = data['datos_liberacion']
    pressure_data = data['datos_presion']
    
    # Get saturation pressure
    saturation_pressure = liberation_data.at[3, 'Valor.1']
    
    # Separate data by saturation pressure
    above_pb_data, below_pb_data = separate_by_saturation_pressure(
        pressure_data, saturation_pressure
    )
    
    # Adjust Bo for above saturation pressure
    above_pb_data = adjust_bo_above_pb(
        above_pb_data,
        separator_data.at[1, 'Valor'],
        liberation_data.at[1, 'Valor.1']
    )
    
    # Adjust Bo and Rs for below saturation pressure
    below_pb_data = adjust_properties_below_pb(
        below_pb_data, separator_data, liberation_data
    )
    
    # Assign Rs to above saturation data
    above_pb_data = adjust_rs_above_pb(above_pb_data, below_pb_data)
    
    # Combine and return results
    result = pd.concat([above_pb_data, below_pb_data]).round(4)
    return result


# Legacy function for backward compatibility
def ajuste(ruta: str) -> pd.DataFrame:
    """
    Legacy function for adjusting PVT properties.
    
    Args:
        ruta: Path to the Excel file
        
    Returns:
        DataFrame with adjusted properties
    """
    from data_loader import load_ajuste_data
    data = load_ajuste_data(ruta)
    return adjust_pvt_properties(data)


if __name__ == '__main__':
    from data_loader import load_ajuste_data
    
    ruta = "C:\\Users\\luis\\Documents\\proyecto base de datos\\validacion_pvt_optimizado\\data\\datosv1 ejemplo.xlsx"
    
    # Load data
    data = load_ajuste_data(ruta)
    
    # Adjust PVT properties
    result = adjust_pvt_properties(data)
    print(result)