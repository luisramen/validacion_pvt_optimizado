import pandas as pd

from ajuste_rsbo import adjust_pvt_properties
from data_loader import load_all_data
from data_validator import DataFrameValidator
from pruebas_volumetricas import y_function, material_balance, inequality_check, density_test
from const_eqavc_refactored import calculate_complete_cvd_equilibrium_constants
from const_eqld_refactored import calculate_complete_equilibrium_constants

#cargar todos los datos del excel
ruta = "C:\\Users\\luis\\Documents\\proyecto base de datos\\validacion_pvt_optimizado\\data\\datosv1 ejemplo.xlsx"
data = load_all_data(ruta)

registered_tests = [
    {
        'nombre': 'Función Y',
        'dataframes_requeridos': ['funcion_y'],
        'funcion': y_function
    },
    {
        'nombre': 'Balance',
        'dataframes_requeridos': ['balance'],
        'funcion': material_balance
    },
    {
        'nombre': 'Desigualdad',
        'dataframes_requeridos': ['desigualdad'],
        'funcion': inequality_check
    },
    {
        'nombre': 'Densidad',
        'dataframes_requeridos': ['densidad', 'separador'],
        'funcion': density_test,
        'requiere_dict': True
    },
    {
        'nombre': 'AVC',
        'dataframes_requeridos': ['datos_yac_cvd', 'fluido_original_cvd', 'gas_etapas_cvd', 'aceite_residual_cvd',
        'exp_cvd', 'masa_c7_gas_cvd'],
        'funcion': calculate_complete_cvd_equilibrium_constants,
        'requiere_dict': True
    },
    {
        'nombre': 'ld',
        'dataframes_requeridos': ['datos_yac_dl', 'fluido_original_dl', 'gas_etapas_dl', 'aceite_residual_dl',
        'exp_dl', 'masa_c7_gas_dl'],
        'funcion': calculate_complete_equilibrium_constants,
        'requiere_dict': True
    },
    {
        'nombre': 'Ajuste',
        'dataframes_requeridos': ['datos_separador', 'datos_liberacion', 'datos_presion'],
        'funcion': adjust_pvt_properties,
        'requiere_dict': True
    }
]

availability = {}
flat_dataframes = {}

def validate_dataframe(df, nombre):
    """Validate a DataFrame and show the report.
    
    Returns:
        bool: True if DataFrame has data, False if empty
    """
    validator = DataFrameValidator(df, nombre)
    is_valid = validator.validate_not_empty()
    #validator.print_report(show_info=True)
    return is_valid

# See how to save results that are in a nested dictionary
def index_dataframes(datos, prefijo=''):
    """Index all DataFrames, including those nested in dictionaries."""
    for nombre, valor in datos.items():
        if isinstance(valor, pd.DataFrame):
            flat_dataframes[nombre] = valor
            availability[nombre] = validate_dataframe(valor, nombre)
        elif isinstance(valor, dict):
            for nombre2, valor2 in valor.items():
                if isinstance(valor2, pd.DataFrame):
                    flat_dataframes[nombre2] = valor2
                    availability[nombre2] = validate_dataframe(valor2, nombre2)


index_dataframes(data)
print(availability)


print(f"\n{'='*80}")
print("DATA AVAILABILITY")
print(f"{'='*80}")
for nombre, disponible in availability.items():
    estado = "✓ Available" if disponible else "✗ Missing"
    print(f"  {nombre:30s} : {estado}")
print(f"{'='*80}\n")

# Execute tests according to availability
test_results = {}

for test in registered_tests:
    test_name = test['nombre']
    required_dfs = test['dataframes_requeridos']
    function = test['funcion']
    requires_dict = test.get('requiere_dict', False)
    
    # Check if all required DataFrames are available
    can_execute = all(availability.get(df_req, False) for df_req in required_dfs)
    
    if can_execute:
        print(f"\n▶ Executing test: {test_name}")
        try:
            if requires_dict:
                # Prepare dictionary with required DataFrames
                test_data = {df_name: flat_dataframes[df_name] for df_name in required_dfs}
                result = function(test_data)
            else:
                # Pass individual DataFrames as arguments
                dfs = [flat_dataframes[df_name] for df_name in required_dfs]
                result = function(*dfs)
            
            test_results[test_name] = {'status': 'success', 'resultado': result}
            print(f"  ✓ {test_name} completed successfully")
            
        except Exception as e:
            test_results[test_name] = {'status': 'error', 'error': str(e)}
            print(f"  ✗ Error in {test_name}: {e}")
    else:
        missing = [df for df in required_dfs if not availability.get(df, False)]
        test_results[test_name] = {'status': 'skipped', 'faltantes': missing}
        print(f"\n⊘ Skipping test: {test_name}")
        print(f"  Missing DataFrames: {', '.join(missing)}")

print(f"\n{'='*80}")
print("EXECUTION SUMMARY")
print(f"{'='*80}")
successful = sum(1 for r in test_results.values() if r['status'] == 'success')
errors = sum(1 for r in test_results.values() if r['status'] == 'error')
skipped = sum(1 for r in test_results.values() if r['status'] == 'skipped')
print(f"  Successful: {successful}")
print(f"  With errors: {errors}")
print(f"  Skipped: {skipped}")
print(f"{'='*80}\n")

print(test_results)