# 🚀 Guía de Inicio Rápido - Sistema de Validación PVT

## ⚡ Instalación en 3 Pasos

### 1️⃣ Instalar Dependencias

Abre una terminal en la carpeta del proyecto y ejecuta:

```bash
pip install -r requirements.txt
```

### 2️⃣ Ejecutar la Aplicación

**Opción A - Usando el script (Windows):**
```bash
run_gui.bat
```

**Opción B - Desde la terminal:**
```bash
streamlit run src/gui/app.py
```

**Opción C - Con Python:**
```bash
python -m streamlit run src/gui/app.py
```

### 3️⃣ Usar la Aplicación

La aplicación se abrirá automáticamente en tu navegador en:
```
http://localhost:8501
```

---

## 📊 Uso Básico

### Flujo de Trabajo Típico:

```
1. Cargar Datos
   ↓
2. Verificar Datos
   ↓
3. Ejecutar Pruebas
   ↓
4. Ver Resultados
   ↓
5. Exportar
```

### Ejemplo Práctico:

1. **Ir a "📊 Carga de Datos"**
   - Clic en "📁 Cargar desde Excel"
   - Seleccionar archivo (ej: `data/datosv1 ejemplo.xlsx`)
   - Esperar confirmación ✅

2. **Ir a "🧪 Ejecutar Pruebas"**
   - Marcar las pruebas deseadas (ej: ☑ Función Y, ☑ Balance)
   - Clic en "▶️ Ejecutar Pruebas"
   - Esperar a que termine

3. **Ir a "📈 Ver Resultados"**
   - Revisar resumen
   - Explorar pestañas de resultados
   - Ver gráficos
   - Clic en "📥 Descargar Excel"

---

## 📁 Estructura de Archivos Excel

Tu archivo Excel debe tener estas hojas (según las pruebas que necesites):

### Hojas Básicas:

| Hoja | Columnas Requeridas |
|------|---------------------|
| **Funcion Y** | `Presión kg/cm2`, `Vr` |
| **Balance** | `Presión kg/cm2`, `Bo m3/m3`, `ρo g/cm3`, `γg 1`, `Rs m3/m3`, `Bg m3/m3` |
| **Densidad** | `Parámetro`, `Valor` + datos del separador |

### Hojas Avanzadas:

- **AN-LD**: Para prueba de Liberación Diferencial
- **AV-AVC** o **GC-AVC**: Para prueba de Agotamiento a Volumen Constante
- **Ajuste**: Para ajuste de propiedades PVT

---

## 🎯 Pruebas Disponibles

| Prueba | Descripción | Datos Requeridos |
|--------|-------------|------------------|
| **Función Y** | Cálculo de función Y | `funcion_y` |
| **Balance** | Balance de materia | `balance` |
| **Desigualdad** | Verificación de condiciones | `desigualdad` |
| **Densidad** | Prueba de densidad | `densidad`, `separador` |
| **AVC** | Constantes de equilibrio CVD | 6 tablas CVD |
| **LD** | Constantes de equilibrio DL | 6 tablas DL |
| **Ajuste** | Ajuste de propiedades | 3 tablas de ajuste |

---

## 🔧 Solución Rápida de Problemas

### ❌ Error: "ModuleNotFoundError: No module named 'streamlit'"

**Solución:**
```bash
pip install streamlit
```

### ❌ Error al cargar archivo Excel

**Solución:**
- Verifica que sea `.xlsx` (no `.xls`)
- Revisa que las hojas tengan los nombres correctos
- Asegúrate de que las columnas coincidan

### ❌ Pruebas no disponibles

**Solución:**
- Ve a "📋 Visualización de Datos"
- Verifica qué datos faltan
- Carga los datos faltantes

### ❌ La aplicación no se abre en el navegador

**Solución:**
- Abre manualmente: `http://localhost:8501`
- Si el puerto está ocupado, Streamlit usará otro (revisa la terminal)

---

## 💡 Tips Útiles

### ✅ Mejores Prácticas:

1. **Siempre valida tus datos** antes de ejecutar pruebas
2. **Guarda resultados** antes de cerrar la aplicación
3. **Usa archivos de ejemplo** para familiarizarte con el formato
4. **Revisa las advertencias** de validación

### ⚡ Atajos:

- **Reiniciar todo**: Botón "🔄 Reiniciar Todo" en el sidebar
- **Limpiar resultados**: Botón "🗑️ Limpiar Resultados" en la sección de pruebas
- **Recargar página**: Presiona `R` en el teclado

### 📊 Visualización:

- Expande los gráficos para ver detalles
- Descarga tablas individuales como CSV
- Usa el modo oscuro en Settings → Theme

---

## 📞 ¿Necesitas Ayuda?

1. **Consulta el README completo**: `README_GUI.md`
2. **Revisa la documentación** en la página de inicio de la app
3. **Verifica los archivos de ejemplo** en la carpeta `data/`

---

## 🎉 ¡Listo!

Ya puedes empezar a validar tus datos PVT. 

**Archivo de ejemplo incluido:**
```
data/datosv1 ejemplo.xlsx
```

¡Pruébalo primero para familiarizarte con el sistema!
