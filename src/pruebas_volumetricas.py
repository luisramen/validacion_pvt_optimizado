# -*- coding: utf-8 -*-
"""
Created on Thu Jul 20 13:16:43 2023

@author: luis
"""

from typing import Final
import numpy as np
import pandas as pd


# Constants
CONVERSION_FACTOR: Final[float] = round((10.732 * (60 + 459.67) / 14.696), 8)
AIR_DENSITY: Final[float] = round(14.696 * 28.96 / (10.732 * (60 + 459.67)), 8)
WATER_DENSITY: Final[float] = round(0.999015 * 30.48**3 / 453.59237, 8)
INITIAL_VRO: Final[float] = 1000.0

def funcionY(ruta: str) -> pd.DataFrame:
    """Calculate Y function from pressure data."""
    datos = pd.read_excel(ruta, 'Funcion Y')
    initial_pressure = datos['Presión kg/cm2'][0]
    
    datos['funcion Y'] = (initial_pressure - datos['Presión kg/cm2']) / (
        datos['Presión kg/cm2'] * (datos['Vr'] - 1)
    )
    
    datos = datos.fillna(0)
    datos = datos[~(datos['funcion Y'] == 0)]
    return datos.round({'funcion Y': 4})

def balanceMateria(ruta: str) -> pd.DataFrame:
    """Calculate material balance and error percentages."""
    df = pd.read_excel(ruta, 'Balance')
    #len_df = len(df)
    
    # Calculate initial mass
    df['mo'] = INITIAL_VRO * df['Bo m3/m3'] * df['ρo g/cm3']
    
    # Calculate gas mass and volume
    mg = np.diff(df['mo']) * -1
    df['mg'] = pd.Series(np.append(mg, 0))
    
    vg = CONVERSION_FACTOR * mg / (453.59 * 28.96 * df['γg 1'].iloc[1:].values) # result in ft**3
    df['Vg'] = pd.Series(np.append(vg, 0))
    
    # Calculate Rs
    dif_rs_calc = np.array([v / (INITIAL_VRO / 30.48**3) for v in df['Vg'].iloc[:-1]]) # result in m**3/m**3
    rs_calc = np.append(np.cumsum(dif_rs_calc[::-1])[::-1], 0)
    
    df['Rscalc'] = rs_calc
    df['error %'] = np.abs((df['Rscalc'] - df['Rs m3/m3']) / df['Rs m3/m3'] * 100).round(2)
    df['error'] = ((df['Rscalc'] - df['Rs m3/m3']) / df['Rs m3/m3'] * 100)
    df = df.fillna(0)
    return df[['Presión kg/cm2', 'Rs m3/m3', 'Rscalc', 'error %', 'error']].round(2)

def desigualdad(ruta: str) -> pd.DataFrame:
    """Check inequality conditions for volumetric data."""
    df = pd.read_excel(ruta, 'Balance')[['Presión kg/cm2', 'Bo m3/m3', 'Rs m3/m3', 'Bg m3/m3']]
    
    pressure_diff = -np.diff(df['Presión kg/cm2'])
    bo_diff = -np.diff(df['Bo m3/m3'])
    rs_diff = -np.diff(df['Rs m3/m3'])
    df['bo/P'] = pd.Series(np.append(bo_diff / pressure_diff, 0))

    df['Bg*Rs/P'] = pd.Series(np.append(
        df['Bg m3/m3'].iloc[1:].values * rs_diff / pressure_diff, 0
    ))
    
    df['condicion'] = np.where(
        df['bo/P'] < df['Bg*Rs/P'],
        'Cumple',
        'No cumple'
    )
    df = df[~((df['bo/P'] == 0) & (df['Bg*Rs/P'] == 0))]
    return df[['Presión kg/cm2', 'bo/P', 'Bg*Rs/P', 'condicion']].fillna('').round(5)

def pruebaDensidad(ruta: str) -> pd.DataFrame:
    """Calculate and verify oil density."""
    densidad_df = pd.read_excel(ruta, 'Densidad', usecols='A:B')
    sep_df = pd.read_excel(ruta, 'Densidad', usecols='D:F').set_index('etapas')
    
    # Calculate oil density
    den_oil_calc = (
        (densidad_df.at[1, 'Valor'] * WATER_DENSITY / densidad_df.at[2, 'Valor']) +
        (AIR_DENSITY * (sep_df[['Gravedad especifica', 'Rs']].prod(axis=1).sum()) / 
         densidad_df.at[2, 'Valor'])
    )
    
    # Convert units from lb/ft3 to g/cm3
    den_oil_calc_gcm3 = round(den_oil_calc * 453.5937 / 30.48**3, 5)
    error_percent = round(abs((den_oil_calc_gcm3 - densidad_df.at[0, 'Valor']) / 
                             densidad_df.at[0, 'Valor']) * 100, 2)
    
    return pd.DataFrame({
        'densidad': [densidad_df.at[0, 'Valor']],
        'densidad calc': [den_oil_calc_gcm3],
        'error %': [error_percent]
    })


if __name__ == '__main__':
    ruta = "C:\\Users\\luis\\Documents\\proyecto base de datos\\validacion_pvt_optimizado\\data\\datosv1 ejemplo.xlsx"
    fun_y = funcionY(ruta)
    print(fun_y)

    # balance_result = balanceMateria(ruta)
    # print(balance_result)

    # desigualdad_result = desigualdad(ruta)
    # print(desigualdad_result)

    # densidad_result = pruebaDensidad(ruta)
    # print(densidad_result)