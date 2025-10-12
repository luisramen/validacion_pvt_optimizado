# -*- coding: utf-8 -*-
"""
Created on Wed Sep 13 14:24:36 2023

@author: luis
"""

import pandas as pd
import numpy as np
#import matplotlib.pyplot as plt
# import sys

tipo_hc = 'aceite negro'      #1 solo valor
densidad = 0.6566
masamolecular_o = 270
masamol_c7 = 291

def lib(ruta):
    datosyac = pd.read_excel(ruta, 'AN-LD', usecols=('A,B'))
    datosfluido_ori = pd.read_excel(ruta, 'AN-LD', usecols=('D:F'))
    gascomp_etapas = pd.read_excel(ruta, 'AN-LD', usecols=('H:O') )
    aceite_residual = pd.read_excel(ruta, 'AN-LD', usecols=('Q,R'), na_filter=True )
    exp_ld = pd.read_excel(ruta, 'AN-LD', usecols=('t:V') )
    m_c7gas = pd.read_excel(ruta, 'AN-LD', usecols=('X:Z') )
    
    datosyac.dropna(inplace=True)
    exp_ld.dropna(inplace=True)
    gascomp_etapas.dropna(axis=1,how='all',inplace=True)
    m_c7gas.dropna(inplace=True)
    gascomp_etapas.set_index('Componentes', inplace=True)
    #print(exp_ld, '\n', gascomp_etapas)
    len_datos=len(datosfluido_ori)-1
    lendatosexp= len(exp_ld)
    
    datosfluido_ori.at[len_datos,'Recombinado [% Mol]']=100-datosfluido_ori['Recombinado [% Mol]'].sum()
    #%%
    columns = gascomp_etapas.columns.values
    list_col = list(columns[0:])

    for i in range(0,len(list_col)):
        gascomp_etapas.at['C7+',list_col[i]] = 100 - gascomp_etapas[list_col[i]].sum()
        
    #%%
    aceite_residual.at[len_datos,'[% Mol]']=100. - aceite_residual['[% Mol]'].sum()
    
    masa_molar = round(datosfluido_ori[['Masa molecular','Recombinado [% Mol]']].prod(axis=(1)).sum()/100,7)
    Volm_gas = 82.057*((28/1.8)+273.15)/1 #cm**3/mol
    moles_aceite = datosyac.at[5,'Valor']/masa_molar #@sat
    No_std = moles_aceite*datosyac.at[6,'Valor']
    Ng_std = datosyac.at[7,'Valor']/Volm_gas
    relmolar = Ng_std/No_std
    
    for i in range(0,lendatosexp-1):
        exp_ld.at[i+1,'Gp'] = (( exp_ld.at[i,'Rs']-exp_ld.at[i+1,'Rs']))
    
    exp_ld.at[0,'Gpa'] =0
    for i in range(0,lendatosexp-1):
        exp_ld.at[i+1,'Gpa'] = exp_ld.at[i,'Gpa']+ exp_ld.at[i+1,'Gp']
    for i in range(0,lendatosexp):    
        exp_ld.at[i,'fracc gpa'] = exp_ld.at[i,'Gpa']/exp_ld.at[lendatosexp-1,'Gpa']
        exp_ld.at[i,'Ngpa'] = exp_ld.at[i,'fracc gpa']*relmolar
        exp_ld.at[i,'Nc'] = No_std*(1 - exp_ld.at[i,'Ngpa'])
    for i in range(0,lendatosexp-1):    
        exp_ld.at[i+1,'Nge'] = No_std*(exp_ld.at[i+1,'Ngpa'] - exp_ld.at[i,'Ngpa'])
    exp_ld['Noc'] = exp_ld['Nc']    
    
    #%%
    
    gassumprod = np.zeros(len(list_col))
    datosfluido_ori['Masa molecular'][:11].values
    gascomp_etapas[list_col[0]][:'C6']/100
    n = gascomp_etapas[list_col[0]][:'C6'].values/100*datosfluido_ori['Masa molecular'][:11].values
    for i in range(0,len(list_col)):
        gassumprod[i] =(gascomp_etapas[list_col[i]][:'C6'].values/100*datosfluido_ori['Masa molecular'][:11].values).sum()
        # print(gassumprod)
    gassumprod = np.insert(gassumprod, 0, 0)
    #%%
    for i in range(0,lendatosexp-1):
        m_c7gas.at[i+1,'Mge'] = exp_ld.at[i+1,'Nge'] * (gassumprod[i+1]+gascomp_etapas.at['C7+',list_col[i]]\
          * m_c7gas.at[i+1,'M_C7+ (GAS)']/100)#/100
    
    m_c7gas.at[0,'mgea'] = 0  
    for i in range(0,lendatosexp-1): 
        m_c7gas.at[i+1,'mgea'] = m_c7gas.at[i,'mgea'] + m_c7gas.at[i+1,'Mge']
    
    m_c7gas.at[0,'moc'] = masa_molar*exp_ld.at[0,'Noc']
    for i in range(0,lendatosexp-1): 
        m_c7gas.at[i+1,'moc'] = m_c7gas.at[0,'moc'] - m_c7gas.at[i+1,'mgea']
    
    for i in range(0,lendatosexp): 
        m_c7gas.at[i,'Mo'] = m_c7gas.at[i,'moc'] / exp_ld.at[i,'Noc']
        # m_c7gas.at[i,'Mc7+'] = m_c7gas.at[i,'Mo']
        
    moles_fluido = datosfluido_ori[['Componente']].copy()
    moles_fluido['Recombinado'] = datosfluido_ori['Recombinado [% Mol]'] * No_std / 100   
    moles_fluido.at[12,'Componente'] = 'Total'
    moles_fluido.at[12,'Recombinado'] = moles_fluido['Recombinado'].sum()
    moles_fluido.set_index('Componente', inplace=True)
    
    moles_gas = pd.DataFrame(columns=gascomp_etapas.columns,index=gascomp_etapas.index)
       
    for i in range(0,len(list_col)):
        moles_gas[list_col[i]] = gascomp_etapas[list_col[i]] * exp_ld.at[i+1,'Nge'] / 100   
        
        # moles_fluido.at[12,'Recombinado'] = moles_fluido['Recombinado'].sum()
    
    df_moles_aceite = pd.DataFrame(columns=gascomp_etapas.columns,index=gascomp_etapas.index)
    
    df_moles_aceite[list_col[0]] = moles_fluido['Recombinado'][:12].values - moles_gas[list_col[0]].values
    
    for i in range(1,len(list_col)):
        df_moles_aceite[list_col[i]] = df_moles_aceite[list_col[i-1]].values - moles_gas[list_col[i]].values
    
    for i in range(0,len(list_col)):
        df_moles_aceite.at['Total',list_col[i]] = df_moles_aceite[list_col[i]].sum()
    
    comp_liq = pd.DataFrame(columns=df_moles_aceite.columns,index=df_moles_aceite.index)
    for i in range(0,len(list_col)):
       comp_liq[list_col[i]] = df_moles_aceite[list_col[i]]/df_moles_aceite.at['Total',list_col[i]] * 100
    
    comp_liq.drop('Total')
    const_equilibrio = pd.DataFrame(columns=gascomp_etapas.columns,index=gascomp_etapas.index)
    for i in range(0,len(list_col)):
        const_equilibrio[list_col[i]] = gascomp_etapas[list_col[i]]/comp_liq[list_col[i]]
        
    const_equilibrio.fillna(value=0,inplace=True)
    # const_equilibrio = const_equilibrio.drop([12],axis=0)
    # const_equilibrio.set_index('Componente', inplace=True)
    #list_col[::-1]
    #grafica = const_equilibrio.reindex(list_col[::-1],axis='columns')
    #del grafica[1.04]
    #grafica.T.plot(grid=True, figsize=(10,8))
    #plt.yscale('log')
    #plt.xlabel('Presión')
    #plt.ylabel('Constante de equilibrio')
    #plt.show()
    #%% 
    x = (datosfluido_ori['Masa molecular'][:11]*datosfluido_ori['Recombinado [% Mol]'][:11]/100).sum()
    m_c7gas.at[0,'MC7+']= (m_c7gas.at[0,'Mo'] - x)/(datosfluido_ori['Recombinado [% Mol]'][11]/100)
    
    sumprod = np.zeros(len(list_col))
    for i in range(0,len(list_col)):
        sumprod[i] =(comp_liq[list_col[i]][:'C6'].values/100*datosfluido_ori['Masa molecular'][:11].values).sum()
    sumprod = np.insert(sumprod, 0, 0)
    
    for i in range(0,len(list_col)):
        m_c7gas.at[i+1,'MC7+'] = (m_c7gas.at[i+1,'Mo'] - sumprod[i+1])/(comp_liq[list_col[i]]['C7+']/100)
    
    m_c7gas['densidad aceite'] = m_c7gas['moc']/exp_ld['Bo']
    
    
    sumproddengas = np.zeros(len(list_col))
    for i in range(0,len(list_col)):
        sumproddengas[i] =(gascomp_etapas[list_col[i]][:'C6'].values*datosfluido_ori['Masa molecular'][:11].values).sum()
    sumproddengas = np.insert(sumproddengas, 0, 0)
    
    for i in range(0,len(list_col)):
        m_c7gas.at[i+1,'densidad gas'] = (exp_ld.at[i+1,'P [kg/cm2]'] * (sumproddengas[i+1] + gascomp_etapas.at['C7+',list_col[i]] \
        * m_c7gas.at[i+1,'M_C7+ (GAS)'])/100) /(m_c7gas.at[i+1,'Z']*(82.057*1.0332)*(datosyac.at[4,'Valor']+273.15))
            
        m_c7gas['error densidad aceite'] = (np.abs((m_c7gas['densidad aceite'] - m_c7gas['ρo [g/cm3]'])/m_c7gas['ρo [g/cm3]'] * 100)).round(2)
        
        
    #error_masamolo = (100 * (m_c7gas['Mo'][lendatosexp] - masamolecular_o) / masamolecular_o).round(4)
    #error_masamolc7 = (100 * (m_c7gas['MC7+'][lendatosexp] - masamol_c7) / masamol_c7).round(4)
    result_lib = const_equilibrio.reset_index().round(4)
    return result_lib


if __name__ == '__main__':
    
    ruta = "C:\\Users\\luis\\Documents\\proyecto base de datos\\validacion_pvt_optimizado\\data\\datosv1 ejemplo.xlsx"
    
    const_equilibrio = lib(ruta)
    print(const_equilibrio)