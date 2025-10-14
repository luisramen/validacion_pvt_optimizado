import pandas as pd

from ajuste_rsbo import ajustar_propiedades_pvt
from data_loader import load_all_data
from data_validator import DataFrameValidator
from pruebas_volumetricas import funcion_y, balance_materia, desigualdad, prueba_densidad
from const_eqavc_refactored import calcular_constantes_equilibrio_cvd_completo
from const_eqld_refactored import calcular_constantes_equilibrio_completo

#cargar todos los datos del excel
ruta = "C:\\Users\\luis\\Documents\\proyecto base de datos\\validacion_pvt_optimizado\\data\\datosv1 ejemplo.xlsx"
data = load_all_data(ruta)

pruebas_registradas = [
    {
        'nombre': 'Función Y',
        'dataframes_requeridos': ['funcion_y'],
        'funcion': funcion_y
    },
    {
        'nombre': 'Balance',
        'dataframes_requeridos': ['balance'],
        'funcion': balance_materia
    },
    {
        'nombre': 'Desigualdad',
        'dataframes_requeridos': ['desigualdad'],
        'funcion': desigualdad
    },
    {
        'nombre': 'Densidad',
        'dataframes_requeridos': ['densidad', 'separador'],
        'funcion': prueba_densidad,
        'requiere_dict': True
    },
    {
        'nombre': 'AVC',
        'dataframes_requeridos': ['datos_yac_cvd', 'fluido_original_cvd', 'gas_etapas_cvd', 'aceite_residual_cvd',
        'exp_cvd', 'masa_c7_gas_cvd'],
        'funcion': calcular_constantes_equilibrio_cvd_completo,
        'requiere_dict': True
    },
    {
        'nombre': 'ld',
        'dataframes_requeridos': ['datos_yac_dl', 'fluido_original_dl', 'gas_etapas_dl', 'aceite_residual_dl',
        'exp_dl', 'masa_c7_gas_dl'],
        'funcion': calcular_constantes_equilibrio_completo,
        'requiere_dict': True
    },
    {
        'nombre': 'Ajuste',
        'dataframes_requeridos': ['datos_separador', 'datos_liberacion', 'datos_presion'],
        'funcion': ajustar_propiedades_pvt,
        'requiere_dict': True
    }
]

disponibilidad = {}
dataframes_planos = {}

def validar_dataframe(df, nombre):
    """Valida un DataFrame y muestra el reporte.
    
    Returns:
        bool: True si el DataFrame tiene datos, False si está vacío
    """
    validator = DataFrameValidator(df, nombre)
    es_valido = validator.validate_not_empty()
    #validator.print_report(show_info=True)
    return es_valido

# ver la forma de guardar en un diccionario los resultados que estan en un diccionario anidado
def indexar_dataframes(datos, prefijo=''):
    """Indexa todos los DataFrames, incluyendo los anidados en diccionarios."""
    for nombre, valor in datos.items():
        if isinstance(valor, pd.DataFrame):
            dataframes_planos[nombre] = valor
            disponibilidad[nombre] = validar_dataframe(valor, nombre)
        elif isinstance(valor, dict):
            for nombre2, valor2 in valor.items():
                if isinstance(valor2, pd.DataFrame):
                    dataframes_planos[nombre2] = valor2
                    disponibilidad[nombre2] = validar_dataframe(valor2, nombre2)


indexar_dataframes(data)
print(disponibilidad)


print(f"\n{'='*80}")
print("DISPONIBILIDAD DE DATOS")
print(f"{'='*80}")
for nombre, disponible in disponibilidad.items():
    estado = "✓ Disponible" if disponible else "✗ Faltante"
    print(f"  {nombre:30s} : {estado}")
print(f"{'='*80}\n")

# Ejecutar pruebas según disponibilidad
resultados_pruebas = {}

for prueba in pruebas_registradas:
    nombre_prueba = prueba['nombre']
    dfs_requeridos = prueba['dataframes_requeridos']
    funcion = prueba['funcion']
    requiere_dict = prueba.get('requiere_dict', False)
    
    # Verificar si todos los DataFrames requeridos están disponibles
    puede_ejecutar = all(disponibilidad.get(df_req, False) for df_req in dfs_requeridos)
    
    if puede_ejecutar:
        print(f"\n▶ Ejecutando prueba: {nombre_prueba}")
        try:
            if requiere_dict:
                # Preparar diccionario con los DataFrames requeridos
                datos_prueba = {df_nombre: dataframes_planos[df_nombre] for df_nombre in dfs_requeridos}
                resultado = funcion(datos_prueba)
            else:
                # Pasar DataFrames individuales como argumentos
                dfs = [dataframes_planos[df_nombre] for df_nombre in dfs_requeridos]
                resultado = funcion(*dfs)
            
            resultados_pruebas[nombre_prueba] = {'status': 'success', 'resultado': resultado}
            print(f"  ✓ {nombre_prueba} completada exitosamente")
            
        except Exception as e:
            resultados_pruebas[nombre_prueba] = {'status': 'error', 'error': str(e)}
            print(f"  ✗ Error en {nombre_prueba}: {e}")
    else:
        faltantes = [df for df in dfs_requeridos if not disponibilidad.get(df, False)]
        resultados_pruebas[nombre_prueba] = {'status': 'skipped', 'faltantes': faltantes}
        print(f"\n⊘ Omitiendo prueba: {nombre_prueba}")
        print(f"  DataFrames faltantes: {', '.join(faltantes)}")

print(f"\n{'='*80}")
print("RESUMEN DE EJECUCIÓN")
print(f"{'='*80}")
exitosas = sum(1 for r in resultados_pruebas.values() if r['status'] == 'success')
errores = sum(1 for r in resultados_pruebas.values() if r['status'] == 'error')
omitidas = sum(1 for r in resultados_pruebas.values() if r['status'] == 'skipped')
print(f"  Exitosas: {exitosas}")
print(f"  Con errores: {errores}")
print(f"  Omitidas: {omitidas}")
print(f"{'='*80}\n")

print(resultados_pruebas)