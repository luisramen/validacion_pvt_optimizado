# -*- coding: utf-8 -*-
"""
PVT Property Adjustment Calculator

Adjusts Rs (solution gas-oil ratio) and Bo (oil formation volume factor)
based on separator conditions and differential liberation data.
"""

import pandas as pd
from typing import Dict, Tuple


def separar_por_presion_saturacion(
    datos_presion: pd.DataFrame,
    presion_saturacion: float
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Separate pressure data into above and below saturation pressure.
    
    Args:
        datos_presion: Pressure data with P, Bo, Rs columns
        presion_saturacion: Saturation pressure value
        
    Returns:
        Tuple of (datos_sobre_pb, datos_bajo_pb)
    """
    datos_sobre_pb = datos_presion.loc[
        datos_presion['P (a) kg/cm2'] > presion_saturacion
    ].copy()
    
    datos_bajo_pb = datos_presion.loc[
        datos_presion['P (a) kg/cm2'] <= presion_saturacion
    ].copy()
    
    return datos_sobre_pb, datos_bajo_pb


def ajustar_bo_sobre_pb(
    datos_sobre_pb: pd.DataFrame,
    bo_sep: float,
    bo_lib: float
) -> pd.DataFrame:
    """
    Adjust Bo for pressures above saturation pressure.
    
    Args:
        datos_sobre_pb: Data for pressures above saturation
        bo_sep: Bo value from separator
        bo_lib: Bo value from liberation
        
    Returns:
        DataFrame with adjusted Bo column
    """
    factor_ajuste = bo_sep / bo_lib
    datos_sobre_pb['Bo ajustado m3/m3'] = datos_sobre_pb['Bo m3/m3'] * factor_ajuste
    return datos_sobre_pb


def ajustar_propiedades_bajo_pb(
    datos_bajo_pb: pd.DataFrame,
    datos_separador: pd.DataFrame,
    datos_liberacion: pd.DataFrame
) -> pd.DataFrame:
    """
    Adjust Bo and Rs for pressures below saturation pressure.
    
    Args:
        datos_bajo_pb: Data for pressures below saturation
        datos_separador: Separator data
        datos_liberacion: Liberation data
        
    Returns:
        DataFrame with adjusted Bo and Rs columns
    """
    bo_sep = datos_separador.at[1, 'Valor']
    bo_lib_sat = datos_liberacion.at[1, 'Valor.1']
    bo_lib_res = datos_liberacion.at[2, 'Valor.1']
    rs_sep = datos_separador.at[0, 'Valor']
    rs_lib = datos_liberacion.at[0, 'Valor.1']
    
    # Calculate adjustment factor for Bo interpolation
    factor_bo = (bo_lib_res - bo_sep) / (bo_lib_sat - bo_lib_res)
    
    # Adjust Bo using interpolation formula
    datos_bajo_pb['Bo ajustado m3/m3'] = (
        bo_sep + (bo_lib_sat - datos_bajo_pb['Bo m3/m3']) * factor_bo
    )
    
    # Adjust Rs using separator/liberation ratio
    datos_bajo_pb['Rs ajustado m3/m3'] = (
        datos_bajo_pb['Rs m3/m3'] * (rs_sep / rs_lib)
    )
    
    return datos_bajo_pb


def ajustar_rs_sobre_pb(
    datos_sobre_pb: pd.DataFrame,
    datos_bajo_pb: pd.DataFrame
) -> pd.DataFrame:
    """
    Assign Rs value from saturation point to all above saturation data.
    
    Args:
        datos_sobre_pb: Data for pressures above saturation
        datos_bajo_pb: Data for pressures below saturation
        
    Returns:
        DataFrame with Rs values assigned
    """
    # Get Rs at saturation pressure (first point in below saturation data)
    rs_saturacion = datos_bajo_pb['Rs ajustado m3/m3'].iloc[0]
    datos_sobre_pb['Rs ajustado m3/m3'] = rs_saturacion
    return datos_sobre_pb


def ajustar_propiedades_pvt(data: Dict[str, pd.DataFrame]) -> pd.DataFrame:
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
    datos_separador = data['datos_separador']
    datos_liberacion = data['datos_liberacion']
    datos_presion = data['datos_presion']
    
    # Get saturation pressure
    presion_saturacion = datos_liberacion.at[3, 'Valor.1']
    
    # Separate data by saturation pressure
    datos_sobre_pb, datos_bajo_pb = separar_por_presion_saturacion(
        datos_presion, presion_saturacion
    )
    
    # Adjust Bo for above saturation pressure
    datos_sobre_pb = ajustar_bo_sobre_pb(
        datos_sobre_pb,
        datos_separador.at[1, 'Valor'],
        datos_liberacion.at[1, 'Valor.1']
    )
    
    # Adjust Bo and Rs for below saturation pressure
    datos_bajo_pb = ajustar_propiedades_bajo_pb(
        datos_bajo_pb, datos_separador, datos_liberacion
    )
    
    # Assign Rs to above saturation data
    datos_sobre_pb = ajustar_rs_sobre_pb(datos_sobre_pb, datos_bajo_pb)
    
    # Combine and return results
    resultado = pd.concat([datos_sobre_pb, datos_bajo_pb]).round(4)
    return resultado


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
    return ajustar_propiedades_pvt(data)


if __name__ == '__main__':
    from data_loader import load_ajuste_data
    
    ruta = "C:\\Users\\luis\\Documents\\proyecto base de datos\\validacion_pvt_optimizado\\data\\datosv1 ejemplo.xlsx"
    
    # Load data
    data = load_ajuste_data(ruta)
    
    # Adjust PVT properties
    resultado = ajustar_propiedades_pvt(data)
    print(resultado)