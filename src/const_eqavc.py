# -*- coding: utf-8 -*-
"""
Created on Wed Sep 13 08:33:41 2023

@author: luis
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
# import sys

# tipo_hc = 'aceite volatil'      #puede tomar dos valores: aceite volatil o gas y condensado
densidad = 0.6566
masamolecular_o = 196.73
masamol_c7 = 213.23

def constant_equilibrio(ruta, tipo_hc):
    if tipo_hc == 'Aceite volátil':
        datosyac = pd.read_excel(ruta, 'AV-AVC', usecols=('A,B'))
        datosfluido_ori = pd.read_excel(ruta, 'AV-AVC', usecols=('D:F'))
        gascomp_etapas = pd.read_excel(ruta, 'AV-AVC', usecols=('H:N') )
        aceite_residual = pd.read_excel(ruta, 'AV-AVC', usecols=('P,Q'), na_filter=True )
        exp_cvd = pd.read_excel(ruta, 'AV-AVC', usecols=('S:W') )
        m_c7gas = pd.read_excel(ruta, 'AV-AVC', usecols=('Y') )
    elif tipo_hc == 'Gas y condensado':
        datosyac = pd.read_excel(ruta, 'GC-AVC', usecols=('A,B'))
        datosfluido_ori = pd.read_excel(ruta, 'GC-AVC', usecols=('D:F'))
        gascomp_etapas = pd.read_excel(ruta, 'GC-AVC', usecols=('H:N') )
        aceite_residual = pd.read_excel(ruta, 'GC-AVC', usecols=('P,Q'), na_filter=True )
        exp_cvd = pd.read_excel(ruta, 'GC-AVC', usecols=('S:W') )
        m_c7gas = pd.read_excel(ruta, 'GC-AVC', usecols=('Y') )
    datosyac.dropna(inplace=True)
    exp_cvd.dropna(inplace=True)
    m_c7gas.dropna(inplace=True)

    len_datos=len(datosfluido_ori)-1
    datosfluido_ori.at[len_datos,'Recombinado [% Mol]']=100-datosfluido_ori['Recombinado [% Mol]'].sum()
    print(datosfluido_ori)
    columns = gascomp_etapas.columns.values
    list_col = list(columns[1:])
    for i in range(0,len(list_col)):
        gascomp_etapas.at[len_datos,list_col[i]]=100. - gascomp_etapas[list_col[i]].sum()
    
    aceite_residual.at[len_datos,'[% Mol]']=100. - aceite_residual['[% Mol]'].sum()
    
    #condicional para tipo de aceite se calcula diferente  moles totales 
    masa_molar = datosfluido_ori[['Masa molecular','Recombinado [% Mol]']].prod(axis=(1)).sum()/100
    
    if tipo_hc == 'Gas y condensado':
        moles_totales = exp_cvd.at[0,'Presion']/(82.057*1.0332*exp_cvd.at[0,'Z']*(datosyac.at[4,'Valor']+273.15))
       
    else:
        moles_totales = densidad/masa_molar
        
    masa_t = masa_molar*moles_totales
    
    # condicional Ng Nl cambia primer valor de acuerdo al tipo de fluido
    for i in range(0,7):
        exp_cvd.at[i,'Nj'] = moles_totales*(1-exp_cvd.at[i,'Gpa [% mol]']/100)
        exp_cvd.at[i,'Ng'] = exp_cvd.at[i,'Presion']*(1-exp_cvd.at[i,'Con [% vol]']/100)/(82.057*1.0332*exp_cvd.at[i,'Z']*(datosyac.at[4,'Valor']+273.15))
        exp_cvd.at[i,'Nl'] = exp_cvd.at[i,'Nj'] - exp_cvd.at[i,'Ng']
    # sys.exit()
    if tipo_hc == 'Aceite volátil': 
        exp_cvd.at[0,'Ng'] = 0
        exp_cvd.at[0,'Nl'] = exp_cvd.at[0,'Nj']
        
    for i in range(0,6):
        exp_cvd.at[i+1,'S'] = ((exp_cvd.at[i+1,'Gpa [% mol]'] - exp_cvd.at[i,'Gpa [% mol]'])/100)*moles_totales
    
     
    for i in range(0,7):
        exp_cvd.at[i,'Z2 calc'] = exp_cvd.at[i,'Presion'] /(82.057*1.0332*exp_cvd.at[i,'Nj']*(datosyac.at[4,'Valor']+273.15))
        if tipo_hc == 'Gas y condensado':
            exp_cvd.at[i,'error Z2 calc'] = 100*abs(( exp_cvd.at[i,'Z2 calc']-exp_cvd.at[i,'Z2'])/ exp_cvd.at[i,'Z2'])
    
    columns = gascomp_etapas.columns.values
    list_col = list(columns[1:])
    gas = np.zeros(len(list_col))
    type(gascomp_etapas[list_col[0]][:11])
    for i in range(0,len(list_col)):
        gas[i] =(gascomp_etapas[list_col[i]][:11]*datosfluido_ori['Masa molecular'][:11]).sum()
       
    gas = np.insert(gas, 0, 0)
    
    for i in range(0,7):
        m_c7gas.at[i,'M gas'] = (gas[i]+gascomp_etapas.at[11,list_col[i-1]]\
          * m_c7gas.at[i,'M_C7+ (Gas)'])/100
        
        m_c7gas.at[i,'ms g'] = m_c7gas.at[i,'M gas']*exp_cvd.at[i,'S']
        m_c7gas.at[i,'mg g'] = m_c7gas.at[i,'M gas']*exp_cvd.at[i,'Ng']
    
    #condicional para asignar estos valores de acuerdo al tipo de aceite
    if tipo_hc == 'Gas y condensado':
       m_c7gas.at[0,'mg g'] = masa_molar*exp_cvd.at[0,'Ng']
       m_c7gas.at[0,'mj g'] = m_c7gas.at[0,'mg g']
    else:
        m_c7gas.at[0,'mg g'] = 0
        m_c7gas.at[0,'mj g'] = masa_t
        m_c7gas.at[0,'ml g'] = m_c7gas.at[0,'mj g']
        
    for i in range(0,6):
        m_c7gas.at[i+1,'mj g'] = m_c7gas.at[i,'mj g'] - m_c7gas.at[i+1,'ms g']
    for i in range(1,7): 
        m_c7gas.at[i,'ml g'] = m_c7gas.at[i,'mj g'] - m_c7gas.at[i,'mg g']
        m_c7gas.at[i,'Ml g/mol'] = m_c7gas.at[i,'ml g'] / exp_cvd.at[i,'Nl']
        
    
    # moles_fluido = pd.DataFrame(['Componente', 'Mol'])
    moles_fluido = datosfluido_ori[['Componente','Recombinado [% Mol]']].copy()
    moles_fluido['Recombinado [% Mol]'] = moles_fluido['Recombinado [% Mol]']/100 * exp_cvd.at[0,'Nj']
    
    moles_gas = gascomp_etapas.copy()
    columns1 = moles_gas.columns.values
    list_col1 = list(columns1[0:])
    
    for i in range(0,len(list_col)):
        moles_gas[list_col1[i+1]] = moles_gas[list_col1[i+1]]/100 * exp_cvd.at[i+1,'Ng']
        
    moles_gasextra = gascomp_etapas.copy()
    for i in range(0,len(list_col)):
        moles_gasextra[list_col1[i+1]] = moles_gasextra[list_col1[i+1]]/100 * exp_cvd.at[i+1,'S']
    
    moles_aceite = gascomp_etapas.copy()
    
    resta_molgasex = moles_gasextra.copy()
    # resta_molgasex[list_col1[2]] =   resta_molgasex[list_col1[1]] - resta_molgasex[list_col1[2]]
    for i in range(2,len(list_col1)):
        resta_molgasex[list_col1[i]] =   resta_molgasex[list_col1[i-1]] + resta_molgasex[list_col1[i]]
    
    for i in range(1,len(list_col1)):
        moles_aceite[list_col1[i]] = moles_fluido['Recombinado [% Mol]'] - moles_gas[list_col1[i]]\
                                       - resta_molgasex[list_col1[i]] 
        moles_aceite.at[12,list_col1[i]] = moles_aceite[list_col1[i]].sum()
    
    
    comp_aceiteetapas = moles_aceite.copy()
    for i in range(1,len(list_col1)):
        comp_aceiteetapas[list_col1[i]] = 100*moles_aceite[list_col1[i]]/moles_aceite.at[12,list_col1[i]]
    yi_xi = moles_aceite.copy()
    for i in range(1,len(list_col1)):
        yi_xi[list_col1[i]] = gascomp_etapas[list_col1[i]] / comp_aceiteetapas[list_col1[i]]
    #%%
    sumprod = np.zeros(len(list_col))
    for i in range(0,len(list_col)):
        sumprod[i] =(comp_aceiteetapas[list_col[i]][:11].values/100*datosfluido_ori['Masa molecular'][:11].values).sum()
    sumprod = np.insert(sumprod, 0, 0)
    
    for i in range(0,len(list_col)):
        m_c7gas.at[i+1,'MC7+'] = (m_c7gas.at[i+1,'Ml g/mol'] - sumprod[i+1])/(comp_aceiteetapas[list_col[i]][11]/100)
        
    error_masamolo = (100 * (m_c7gas['Ml g/mol'][6] - masamolecular_o) / masamolecular_o).round(4)
    error_masamolc7 = (100 * (m_c7gas['MC7+'][6] - masamol_c7) / masamol_c7).round(4)
    #%%
    
    yi_xi.fillna(value=0,inplace=True)
    yi_xi = yi_xi.drop([12],axis=0).round(4)
    yi_xi.set_index('Componentes', inplace=True)
    list_col[::-1]
    grafica = yi_xi.reindex(list_col[::-1],axis='columns')
    print(grafica)
    grafica.T.plot(grid=True, figsize=(10,8))
    plt.yscale('log')
    plt.xlabel('Presión')
    plt.ylabel('Constante de equilibrio')
    plt.show()
    resultavc = yi_xi.reset_index()
    return resultavc #,error_masamolc7,error_masamolo,m_c7gas

# prueba = constant_equilibrio()