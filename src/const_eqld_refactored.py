# -*- coding: utf-8 -*-
"""
Equilibrium Constants Calculator for differential lib experiment

Calculates equilibrium constants for black oil liberation experiments.
Refactored for better maintainability and separation of concerns.
"""

import pandas as pd
import numpy as np
#import matplotlib.pyplot as plt
from typing import Dict, Tuple, Final

# Physical constants
GAS_CONSTANT: Final[float] = 82.057  # cm³·atm/(mol·K)
STD_TEMP_F: Final[float] = 28.0  # °F
STD_PRESSURE: Final[float] = 1.0  # atm
ATM_TO_KG_CM2: Final[float] = 1.0332


def calcular_propiedades_iniciales(
    datos_yac: pd.DataFrame,
    fluido_original: pd.DataFrame
) -> Dict[str, float]:
    """
    Calculate initial properties of the fluid system.
    
    Args:
        datos_yac: General data and accumulation values
        fluido_original: Original fluid composition
        
    Returns:
        Dictionary with initial properties
    """
    masa_molar = round(
        fluido_original[['Masa molecular', 'Recombinado [% Mol]']]
        .prod(axis=1).sum() / 100,
        7
    )
    
    volumen_molar_gas = GAS_CONSTANT * ((STD_TEMP_F / 1.8) + 273.15) / STD_PRESSURE
    moles_aceite = datos_yac.at[5, 'Valor'] / masa_molar
    No_std = moles_aceite * datos_yac.at[6, 'Valor']
    Ng_std = datos_yac.at[7, 'Valor'] / volumen_molar_gas
    relmolar = Ng_std / No_std
    
    return {
        'masa_molar': masa_molar,
        'moles_aceite': moles_aceite,
        'No_std': No_std,
        'Ng_std': Ng_std,
        'relmolar': relmolar
    }


def completar_composiciones(
    fluido_original: pd.DataFrame,
    gas_etapas: pd.DataFrame,
    aceite_residual: pd.DataFrame
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Complete compositions to 100% by calculating C7+ fraction."""
    len_df = len(fluido_original) - 1
    fluido_original.at[len_df, 'Recombinado [% Mol]'] = (
        100 - fluido_original['Recombinado [% Mol]'].sum()
    )
    
    columns = gas_etapas.columns.values
    for col in columns:
        gas_etapas.at['C7+', col] = 100 - gas_etapas[col].sum()
    
    aceite_residual.at[len_df, '[% Mol]'] = (
        100.0 - aceite_residual['[% Mol]'].sum()
    )
    
    return fluido_original, gas_etapas, aceite_residual


def calcular_datos_liberacion(
    exp_liberacion: pd.DataFrame,
    No_std: float,
    relmolar: float
) -> pd.DataFrame:
    """Calculate liberation experiment data including gas production and moles."""
    lendatosexp = len(exp_liberacion)
    
    # Calculate differential gas production
    for i in range(lendatosexp - 1):
        exp_liberacion.at[i + 1, 'Gp'] = (
            exp_liberacion.at[i, 'Rs'] - exp_liberacion.at[i + 1, 'Rs']
        )
    
    # Calculate accumulated gas production
    exp_liberacion.at[0, 'Gpa'] = 0
    for i in range(lendatosexp - 1):
        exp_liberacion.at[i + 1, 'Gpa'] = (
            exp_liberacion.at[i, 'Gpa'] + exp_liberacion.at[i + 1, 'Gp']
        )
    
    # Calculate fractions and moles
    for i in range(lendatosexp):
        exp_liberacion.at[i, 'fracc gpa'] = (
            exp_liberacion.at[i, 'Gpa'] / exp_liberacion.at[lendatosexp - 1, 'Gpa']
        )
        exp_liberacion.at[i, 'Ngpa'] = exp_liberacion.at[i, 'fracc gpa'] * relmolar
        exp_liberacion.at[i, 'Nc'] = No_std * (1 - exp_liberacion.at[i, 'Ngpa'])
    
    for i in range(lendatosexp - 1):
        exp_liberacion.at[i + 1, 'Nge'] = No_std * (
            exp_liberacion.at[i + 1, 'Ngpa'] - exp_liberacion.at[i, 'Ngpa']
        )
    
    exp_liberacion['Noc'] = exp_liberacion['Nc']
    return exp_liberacion


def calcular_constantes_equilibrio_completo(data: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """
    Main function to calculate equilibrium constants from loaded data.
    
    Args:
        data: Dictionary with loaded data from load_equilibrio_data()
        
    Returns:
        DataFrame with equilibrium constants
    """
    # Extract data
    datos_yac = data['datos_yac_dl']
    fluido_original = data['fluido_original_dl']
    gas_etapas = data['gas_etapas_dl']
    aceite_residual = data['aceite_residual_dl']
    exp_liberacion = data['exp_dl']
    masa_c7_gas = data['masa_c7_gas_dl']
    
    # Step 1: Complete compositions
    fluido_original, gas_etapas, aceite_residual = completar_composiciones(
        fluido_original, gas_etapas, aceite_residual
    )
    
    # Step 2: Calculate initial properties
    props = calcular_propiedades_iniciales(datos_yac, fluido_original)
    
    # Step 3: Calculate liberation data
    exp_liberacion = calcular_datos_liberacion(
        exp_liberacion, props['No_std'], props['relmolar']
    )
    
    # Step 4: Calculate moles in phases
    moles_fluido, moles_gas, moles_aceite = calcular_moles_fases(
        fluido_original, gas_etapas, exp_liberacion, props['No_std']
    )
    
    # Step 5: Calculate liquid composition
    columns = gas_etapas.columns.values
    comp_liq = pd.DataFrame(columns=columns, index=moles_aceite.index)
    for col in columns:
        comp_liq[col] = moles_aceite[col] / moles_aceite.at['Total', col] * 100
    
    # Step 6: Calculate equilibrium constants
    const_equilibrio = pd.DataFrame(columns=columns, index=gas_etapas.index)
    for col in columns:
        const_equilibrio[col] = gas_etapas[col] / comp_liq[col]
    
    const_equilibrio.fillna(value=0, inplace=True)
    
    return const_equilibrio.reset_index().round(4)


def calcular_moles_fases(
    fluido_original: pd.DataFrame,
    gas_etapas: pd.DataFrame,
    exp_liberacion: pd.DataFrame,
    No_std: float
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Calculate moles in fluid, gas, and oil phases."""
    columns = gas_etapas.columns.values
    
    # Calculate fluid moles
    moles_fluido = fluido_original[['Componente']].copy()
    len_df = len(moles_fluido)
    moles_fluido['Recombinado'] = (
        fluido_original['Recombinado [% Mol]'] * No_std / 100
    )
    moles_fluido.at[len_df, 'Componente'] = 'Total'
    moles_fluido.at[len_df, 'Recombinado'] = moles_fluido['Recombinado'].sum()
    moles_fluido.set_index('Componente', inplace=True)
    
    # Calculate gas moles
    moles_gas = pd.DataFrame(columns=columns, index=gas_etapas.index)
    for i, col in enumerate(columns):
        moles_gas[col] = gas_etapas[col] * exp_liberacion.at[i + 1, 'Nge'] / 100
    
    # Calculate oil moles
    moles_aceite = pd.DataFrame(columns=columns, index=gas_etapas.index)
    moles_aceite[columns[0]] = (
        moles_fluido['Recombinado'][:len_df].values - moles_gas[columns[0]].values
    )
    
    for i in range(1, len(columns)):
        moles_aceite[columns[i]] = (
            moles_aceite[columns[i - 1]].values - moles_gas[columns[i]].values
        )
    
    for col in columns:
        moles_aceite.at['Total', col] = moles_aceite[col].sum()
    
    return moles_fluido, moles_gas, moles_aceite


#agregar calculos en el df masa_c7_gas

if __name__ == '__main__':
    from data_loader import load_dl_data
    
    ruta = "C:\\Users\\luis\\Documents\\proyecto base de datos\\validacion_pvt_optimizado\\data\\datosv1 ejemplo.xlsx"
    
    # Load data
    data = load_dl_data(ruta)
    
    # Calculate equilibrium constants
    resultado = calcular_constantes_equilibrio_completo(data)
    print(resultado)
