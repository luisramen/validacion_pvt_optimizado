# -*- coding: utf-8 -*-
"""
CVD Equilibrium Constants Calculator

Calculates equilibrium constants for Constant Volume Depletion (CVD) experiments.
Supports both volatile oil and gas condensate systems.
Refactored for better maintainability and separation of concerns.
"""

import pandas as pd
import numpy as np
from typing import Dict, Tuple, Final, Literal

# Physical constants
GAS_CONSTANT: Final[float] = 82.057  # cm³·atm/(mol·K)
ATM_TO_KG_CM2: Final[float] = 1.0332

# Type alias for hydrocarbon types
tipo_hc = Literal['Aceite volátil', 'Gas y condensado']


def complete_cvd_compositions(
    fluido_original: pd.DataFrame,
    gas_etapas: pd.DataFrame,
    aceite_residual: pd.DataFrame
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Complete compositions to 100% by calculating C7+ fraction.
    
    Args:
        fluido_original: Original fluid composition
        gas_etapas: Gas composition at different stages
        aceite_residual: Residual oil composition
        
    Returns:
        Tuple of completed DataFrames
    """
    len_datos = len(fluido_original) - 1
    
    # Complete original fluid composition
    fluido_original.at[len_datos, 'Recombinado [% Mol]'] = (
        100 - fluido_original['Recombinado [% Mol]'].sum()
    )
    
    # Complete gas stages composition
    columns = gas_etapas.columns.values
    list_col = list(columns[1:])
    for col in list_col:
        gas_etapas.at[len_datos, col] = 100.0 - gas_etapas[col].sum()
    
    # Complete residual oil composition
    aceite_residual.at[len_datos, '[% Mol]'] = (
        100.0 - aceite_residual['[% Mol]'].sum()
    )
    
    return fluido_original, gas_etapas, aceite_residual


def calculate_total_moles(
    tipo_hc: tipo_hc,
    fluido_original: pd.DataFrame,
    exp_cvd: pd.DataFrame,
    datos_yac: pd.DataFrame
) -> Tuple[float, float, float]:
    """
    Calculate total moles based on hydrocarbon type.
    
    Args:
        tipo_hc: Type of hydrocarbon
        fluido_original: Original fluid composition
        exp_cvd: CVD experiment data
        datos_yac: General data
        
    Returns:
        Tuple of (masa_molar, moles_totales, masa_total)
    """
    masa_molar = (
        fluido_original[['Masa molecular', 'Recombinado [% Mol]']]
        .prod(axis=1).sum() / 100
    )
    
    if tipo_hc == 'Gas y condensado':
        moles_totales = exp_cvd.at[0, 'Presion'] / (
            GAS_CONSTANT * ATM_TO_KG_CM2 * exp_cvd.at[0, 'Z'] *
            (datos_yac.at[4, 'Valor'] + 273.15)
        )
    else:  # Aceite volátil
        moles_totales = datos_yac.at[5, 'Valor'] / masa_molar
    
    masa_total = masa_molar * moles_totales
    
    return masa_molar, moles_totales, masa_total


def calculate_cvd_data(
    exp_cvd: pd.DataFrame,
    datos_yac: pd.DataFrame,
    moles_totales: float,
    tipo_hc: tipo_hc
) -> pd.DataFrame:
    """
    Calculate CVD experiment data including moles and Z-factor.
    
    Args:
        exp_cvd: CVD experiment data
        datos_yac: General data
        moles_totales: Total moles
        tipo_hc: Type of hydrocarbon
        
    Returns:
        Updated CVD experiment DataFrame
    """
    #revisar los rangos en los for y num_stages
    num_stages = len(exp_cvd)
    
    # Calculate Nj, Ng, Nl for all stages
    for i in range(num_stages):
        exp_cvd.at[i, 'Nj'] = moles_totales * (1 - exp_cvd.at[i, 'Gpa [% mol]'] / 100)
        
        # Calculate Ng with validation to avoid division by zero
        z_factor = exp_cvd.at[i, 'Z']
        if pd.notna(z_factor) and z_factor != 0:
            denominador = (
                GAS_CONSTANT * ATM_TO_KG_CM2 * z_factor *
                (datos_yac.at[4, 'Valor'] + 273.15)
            )
            exp_cvd.at[i, 'Ng'] = (
                exp_cvd.at[i, 'Presion'] * (1 - exp_cvd.at[i, 'Con [% vol]'] / 100) /
                denominador
            )
        else:
            # If Z is zero or NaN, set Ng to 0 to avoid division error
            exp_cvd.at[i, 'Ng'] = 0
            
        exp_cvd.at[i, 'Nl'] = exp_cvd.at[i, 'Nj'] - exp_cvd.at[i, 'Ng']
    
    # Adjust initial values based on hydrocarbon type
    if tipo_hc == 'Aceite volátil':
        exp_cvd.at[0, 'Ng'] = 0
        exp_cvd.at[0, 'Nl'] = exp_cvd.at[0, 'Nj']
    
    # Calculate S (moles removed)
    for i in range(num_stages-1):
        exp_cvd.at[i + 1, 'S'] = (
            (exp_cvd.at[i + 1, 'Gpa [% mol]'] - exp_cvd.at[i, 'Gpa [% mol]']) / 100
        ) * moles_totales
    
    # Calculate Z2 calc and error
    for i in range(num_stages):
        exp_cvd.at[i, 'Z2 calc'] = exp_cvd.at[i, 'Presion'] / (
            GAS_CONSTANT * ATM_TO_KG_CM2 * exp_cvd.at[i, 'Nj'] *
            (datos_yac.at[4, 'Valor'] + 273.15)
        )
        if tipo_hc == 'Gas y condensado':
            exp_cvd.at[i, 'error Z2 calc'] = 100 * abs(
                (exp_cvd.at[i, 'Z2 calc'] - exp_cvd.at[i, 'Z2']) / exp_cvd.at[i, 'Z2']
            )
    
    return exp_cvd


def calculate_gas_mass(
    masa_c7_gas: pd.DataFrame,
    gas_etapas: pd.DataFrame,
    fluido_original: pd.DataFrame,
    exp_cvd: pd.DataFrame,
    masa_molar: float,
    masa_total: float,
    tipo_hc: tipo_hc
) -> pd.DataFrame:
    """
    Calculate gas mass properties including C7+ molecular mass.
    
    Args:
        masa_c7_gas: C7+ mass DataFrame
        gas_etapas: Gas composition at stages
        fluido_original: Original fluid composition
        exp_cvd: CVD experiment data
        masa_molar: Molar mass of fluid
        masa_total: Total mass
        tipo_hc: Type of hydrocarbon
        
    Returns:
        Updated masa_c7_gas DataFrame
    """
    columns = gas_etapas.columns.values
    list_col = list(columns[1:])
    
    # Calculate sum of products for gas molecular mass
    gas_mass_sum = np.zeros(len(list_col))
    for i, col in enumerate(list_col):
        gas_mass_sum[i] = (
            gas_etapas[col][:11] * fluido_original['Masa molecular'][:11]
        ).sum()
    gas_mass_sum = np.insert(gas_mass_sum, 0, 0)
    
    # Calculate gas molecular mass and masses
    num_st = len(masa_c7_gas)
    len_comp = len(gas_etapas)
    for i in range(num_st):
        masa_c7_gas.at[i, 'M gas'] = (
            gas_mass_sum[i] +
            gas_etapas.at[len_comp-1, list_col[i - 1]] * masa_c7_gas.at[i, 'M_C7+ (Gas)']
        ) / 100
        
        masa_c7_gas.at[i, 'ms g'] = masa_c7_gas.at[i, 'M gas'] * exp_cvd.at[i, 'S']
        masa_c7_gas.at[i, 'mg g'] = masa_c7_gas.at[i, 'M gas'] * exp_cvd.at[i, 'Ng']
    
    # Set initial values based on hydrocarbon type
    if tipo_hc == 'Gas y condensado':
        masa_c7_gas.at[0, 'mg g'] = masa_molar * exp_cvd.at[0, 'Ng']
        masa_c7_gas.at[0, 'mj g'] = masa_c7_gas.at[0, 'mg g']
    else:  # Aceite volátil
        masa_c7_gas.at[0, 'mg g'] = 0
        masa_c7_gas.at[0, 'mj g'] = masa_total
        masa_c7_gas.at[0, 'ml g'] = masa_c7_gas.at[0, 'mj g']
    
    # Calculate cumulative masses
    for i in range(num_st-1):
        masa_c7_gas.at[i + 1, 'mj g'] = (
            masa_c7_gas.at[i, 'mj g'] - masa_c7_gas.at[i + 1, 'ms g']
        )
    
    for i in range(1, num_st):
        masa_c7_gas.at[i, 'ml g'] = (
            masa_c7_gas.at[i, 'mj g'] - masa_c7_gas.at[i, 'mg g']
        )
        masa_c7_gas.at[i, 'Ml g/mol'] = (
            masa_c7_gas.at[i, 'ml g'] / exp_cvd.at[i, 'Nl']
        )
    
    return masa_c7_gas


def calculate_cvd_phase_moles(
    fluido_original: pd.DataFrame,
    gas_etapas: pd.DataFrame,
    exp_cvd: pd.DataFrame
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Calculate moles in different phases for CVD experiment.
    
    Args:
        fluido_original: Original fluid composition
        gas_etapas: Gas composition at stages
        exp_cvd: CVD experiment data
        
    Returns:
        Tuple of (moles_fluido, moles_gas, moles_gasextra, moles_aceite)
    """
    columns = gas_etapas.columns.values
    list_col = list(columns[1:])
    
    # Calculate fluid moles
    moles_fluido = fluido_original[['Componente', 'Recombinado [% Mol]']].copy()
    moles_fluido['Recombinado [% Mol]'] = (
        moles_fluido['Recombinado [% Mol]'] / 100 * exp_cvd.at[0, 'Nj']
    )
    
    # Calculate gas moles
    moles_gas = gas_etapas.copy()
    for i, col in enumerate(list_col):
        moles_gas[col] = moles_gas[col] / 100 * exp_cvd.at[i + 1, 'Ng']
    
    # Calculate extra gas moles (removed)
    moles_gasextra = gas_etapas.copy()
    for i, col in enumerate(list_col):
        moles_gasextra[col] = moles_gasextra[col] / 100 * exp_cvd.at[i + 1, 'S']
    
    # Calculate cumulative removed gas
    resta_molgasex = moles_gasextra.copy()
    for i in range(2, len(columns)):
        resta_molgasex[columns[i]] = (
            resta_molgasex[columns[i - 1]] + resta_molgasex[columns[i]]
        )
    
    # Calculate oil moles
    moles_aceite = gas_etapas.copy()
    for i in range(1, len(columns)):
        moles_aceite[columns[i]] = (
            moles_fluido['Recombinado [% Mol]'] -
            moles_gas[columns[i]] -
            resta_molgasex[columns[i]]
        )
        moles_aceite.at[12, columns[i]] = moles_aceite[columns[i]].sum()
    
    return moles_fluido, moles_gas, moles_gasextra, moles_aceite


def calculate_cvd_equilibrium_constants(
    gas_etapas: pd.DataFrame,
    moles_aceite: pd.DataFrame
) -> pd.DataFrame:
    """
    Calculate equilibrium constants (K values) for CVD experiment.
    
    Args:
        gas_etapas: Gas composition at stages
        moles_aceite: Oil moles at stages
        
    Returns:
        DataFrame with equilibrium constants
    """
    columns = gas_etapas.columns.values
    
    # Calculate oil composition at each stage
    comp_aceite = moles_aceite.copy()
    for col in columns[1:]:
        comp_aceite[col] = 100 * moles_aceite[col] / moles_aceite.at[12, col]
    
    # Calculate equilibrium constants (yi/xi)
    yi_xi = moles_aceite.copy()
    for col in columns[1:]:
        yi_xi[col] = gas_etapas[col] / comp_aceite[col]
    
    yi_xi.fillna(value=0, inplace=True)
    yi_xi = yi_xi.drop([12], axis=0).round(4)
    yi_xi.set_index('Componentes', inplace=True)
    
    return yi_xi, comp_aceite


def calculate_cvd_c7_molecular_mass(
    masa_c7_gas: pd.DataFrame,
    comp_aceite: pd.DataFrame,
    fluido_original: pd.DataFrame,
    gas_etapas: pd.DataFrame
) -> pd.DataFrame:
    """
    Calculate C7+ molecular mass for oil phase in CVD experiment.
    
    Args:
        masa_c7_gas: C7+ mass DataFrame
        comp_aceite: Oil composition at stages
        fluido_original: Original fluid composition
        gas_etapas: Gas composition at stages
        
    Returns:
        Updated masa_c7_gas DataFrame with MC7+ values
    """
    columns = gas_etapas.columns.values
    list_col = list(columns[1:])
    len_comp = len(gas_etapas)
    # Calculate sum of products for liquid
    sumprod = np.zeros(len(list_col))
    for i, col in enumerate(list_col):
        sumprod[i] = (
            comp_aceite[col][:len_comp-1].values / 100 *
            fluido_original['Masa molecular'][:len_comp-1].values
        ).sum()
    sumprod = np.insert(sumprod, 0, 0)
    
    # Calculate C7+ molecular mass at each stage
    for i, col in enumerate(list_col):
        masa_c7_gas.at[i + 1, 'MC7+'] = (
            (masa_c7_gas.at[i + 1, 'Ml g/mol'] - sumprod[i + 1]) /
            (comp_aceite[col][len_comp-1] / 100)
        )
    
    return masa_c7_gas


def calculate_complete_cvd_equilibrium_constants(
    data: Dict[str, pd.DataFrame],
    tipo_hc: tipo_hc
) -> pd.DataFrame:
    """
    Main function to calculate equilibrium constants from CVD data.
    
    Args:
        data: Dictionary with loaded data from load_cvd_data()
        tipo_hc: Type of hydrocarbon
        
    Returns:
        DataFrame with equilibrium constants
    """
    # Extract data
    datos_yac = data['datos_yac_cvd']
    fluido_original = data['fluido_original_cvd']
    gas_etapas = data['gas_etapas_cvd']
    aceite_residual = data['aceite_residual_cvd']
    exp_cvd = data['exp_cvd']
    masa_c7_gas = data['masa_c7_gas_cvd']
    
    # Step 1: Complete compositions
    fluido_original, gas_etapas, aceite_residual = complete_cvd_compositions(
        fluido_original, gas_etapas, aceite_residual
    )
    
    # Step 2: Calculate total moles
    masa_molar, moles_totales, masa_total = calculate_total_moles(
        tipo_hc, fluido_original, exp_cvd, datos_yac
    )
    
    # Step 3: Calculate CVD data
    exp_cvd = calculate_cvd_data(exp_cvd, datos_yac, moles_totales, tipo_hc)
    
    # Step 4: Calculate gas mass properties
    masa_c7_gas = calculate_gas_mass(
        masa_c7_gas, gas_etapas, fluido_original, exp_cvd,
        masa_molar, masa_total, tipo_hc
    )
    
    # Step 5: Calculate moles in phases
    moles_fluido, moles_gas, moles_gasextra, moles_aceite = calculate_cvd_phase_moles(
        fluido_original, gas_etapas, exp_cvd
    )
    
    # Step 6: Calculate equilibrium constants
    yi_xi, comp_aceite = calculate_cvd_equilibrium_constants(gas_etapas, moles_aceite)
    
    # Step 7: Calculate C7+ molecular mass
    masa_c7_gas = calculate_cvd_c7_molecular_mass(
        masa_c7_gas, comp_aceite, fluido_original, gas_etapas
    )
    #step 8: agregar calculo de error en masa molecular de c7
    return yi_xi.reset_index()


if __name__ == '__main__':
    from data_loader import load_cvd_data
    
    ruta = "C:\\Users\\luis\\Documents\\proyecto base de datos\\validacion_pvt_optimizado\\data\\datosv1 ejemplo.xlsx"
    tipo_hc = 'Gas y condensado'  # 'Aceite volátil' or 'Gas y condensado'
    
    # Load data
    data = load_cvd_data(ruta, tipo_hc)
    
    # Calculate equilibrium constants
    resultado = calculate_complete_cvd_equilibrium_constants(data, tipo_hc)
    print(resultado)
