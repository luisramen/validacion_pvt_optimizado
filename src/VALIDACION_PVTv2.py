# -*- coding: utf-8 -*-
"""
Created on Thu Jul 20 13:16:43 2023

@author: luis
"""

import numpy as np
import pandas as pd
#import matplotlib.pyplot as plt

def funy(ruta):
    global datosfuny
    datosfuny = pd.read_excel(ruta, 'Funcion Y' )
    # long = len(datosfuny['Vr'])
    ps = datosfuny['Presión kg/cm2'][0]
    datosfuny['funcion Y']= (ps-datosfuny['Presión kg/cm2'])/(datosfuny['Presión kg/cm2']*\
        (datosfuny['Vr']-1))#.round({'funcion Y': 4})
    
    #x=datosfuny['Presión kg/cm2'][1:]
    #y=datosfuny['funcion Y'][1:]
    #from sklearn.metrics import r2_score
    #z = np.polyfit(x, y, 1)
    #y_hat = np.poly1d(z)(x)
    #r2score = r2_score(y,y_hat)
    #plt.plot(x, y_hat, "r--", lw=1)
    #text = f"$y={z[0]:0.4f}\;x{z[1]:+0.4f}$\n$R^2 = {r2_score(y,y_hat):0.4f}$"
    #plt.gca().text(0.05, 0.95, text,transform=plt.gca().transAxes,
    #      fontsize=14, verticalalignment='top')
    #plt.show()
    # print(datosfuny,'\n')
    datosfuny.fillna(value=0,inplace=True)
    datosfuny = datosfuny.round({'funcion Y':4})
    return datosfuny 
#%%
#Prueba balance de materia

def balance(ruta):
    dfbalance = pd.read_excel(ruta, 'Balance' )
    lendf = len(dfbalance)
    ps = dfbalance['Presión kg/cm2'][0]
    
    Vro = 1000.
    dfbalance['mo']=Vro*dfbalance['Bo m3/m3']*dfbalance['ρo g/cm3']
    
    for i in range(0,lendf-1):
        dfbalance.at[i,'mg'] = dfbalance.at[i,'mo']-dfbalance.at[i+1,'mo']
    
    facconv=round((10.732*(60+459.67)/14.696),8)
    for i in range(0,lendf-1):
        dfbalance.at[i,'Vg']=facconv*dfbalance.at[i,'mg']/(453.59*28.96*dfbalance.at[i+1,'γg 1'])
    
    difRscalc=np.zeros([lendf-1])
    Vg =dfbalance['Vg'].values
    for i in range(0,lendf-1):
        difRscalc[i]=Vg[i]/(Vro/30.48**3)
        
    # difRscalc=np.delete(difRscalc,6)
    difRscalc=difRscalc[::-1]
    Rscalc=np.zeros([lendf-1]) 
    
    Rscalc= np.cumsum(difRscalc)
    Rscalc=Rscalc[::-1]
    Rscalc=np.append(Rscalc, 0)
    dfbalance['Rscalc']=Rscalc
    dfbalance['error %']=(np.abs((dfbalance['Rscalc']-dfbalance['Rs m3/m3'])/dfbalance['Rs m3/m3'])*100).round(2)
    dfbalance['error'] = ((dfbalance['Rscalc']-dfbalance['Rs m3/m3'])/dfbalance['Rs m3/m3'])*100
    dfbalance.fillna(value=0,inplace=True)
    
    dfresultado = dfbalance[['Presión kg/cm2','Rs m3/m3','Rscalc', 'error %', 'error']].copy().round(3)
    # print(dfbalance,'\n')
    return dfresultado
#%%
#Prueba de desigualdad
def desigualdad(ruta):
    dfbalance = pd.read_excel(ruta, 'Balance' )
    dfdesig= dfbalance[['Presión kg/cm2','Bo m3/m3','Rs m3/m3','Bg m3/m3']].copy()
    longdf = len(dfdesig)
    
    dfdesig['bo/P']=np.zeros([longdf])
    dfdesig['Bg*Rs/P']=np.zeros([longdf])
    for i in range(0,longdf-1):
        dfdesig.at[i,'bo/P']=(dfdesig.at[i,'Bo m3/m3']-dfdesig.at[i+1,'Bo m3/m3']) \
            /(dfdesig.at[i,'Presión kg/cm2']-dfdesig.at[i+1,'Presión kg/cm2'])
    
        dfdesig.at[i,'Bg*Rs/P']=dfdesig.at[i+1,'Bg m3/m3']*(dfdesig.at[i,'Rs m3/m3']-dfdesig.at[i+1,'Rs m3/m3']) \
            /(dfdesig.at[i,'Presión kg/cm2']-dfdesig.at[i+1,'Presión kg/cm2'])
        if dfdesig.at[i,'bo/P']<dfdesig.at[i,'Bg*Rs/P']:
            dfdesig.at[i,'condicion']='Cumple'
        else:
            dfdesig.at[i,'condicion']='No cumple'
    dfdesig.fillna(value='',inplace=True)
    resultadodesig = dfdesig[['Presión kg/cm2', 'bo/P','Bg*Rs/P', 'condicion']].copy().round(5)
    
    return resultadodesig #, dfdesig
#%%
#Prueba de densidad 

def pruebadensidad(ruta):
    dfdensidad = pd.read_excel(ruta, 'Densidad', usecols=('A:B'))
    dfsep = pd.read_excel(ruta, 'Densidad', usecols=('D:F'))
    dfsep.set_index('etapas', inplace=True)
    
    denaire=round(14.696*28.96/(10.732*(60+459.67)),8)
    denagua=round(0.999015*30.48**3/453.59237,8)
    #densidad del aceite calculada lb/ft3
    denoil_calc=((dfdensidad.at[1,'Valor']*denagua/dfdensidad.at[2,'Valor'])+(denaire*(dfsep[['Gravedad especifica','Rs']].prod(axis=(1)).sum().round(5))/dfdensidad.at[2,'Valor'])).round(8)
    # cambio de unidades lb/ft3 a g/cm3
    denoil_calc2 = round(denoil_calc*453.5937/30.48**3,5)
    error_porcentual=round(abs((denoil_calc2-dfdensidad.at[0,'Valor'])/dfdensidad.at[0,'Valor'])*100,2)
    #print("Densidadoil calc:" ,denoil_calc2, '\nError: ', error_porcentual)
    # print(dfdensidad.at[0,'Valor'])
    # print(type(dfdensidad.at[0,'Valor']))
    resultdensidad = pd.DataFrame({'densidad': []})
    resultdensidad.at[0,'densidad'] = dfdensidad.at[0,'Valor']
    resultdensidad['densidad calc'] = denoil_calc2
    resultdensidad['error %'] = error_porcentual
    return resultdensidad