
import streamlit as st
import os
import time
import pandas as pd
from validator import TransportValidator

# Configuración de página
st.set_page_config(
    page_title="Validador Transporte 197217",
    page_icon="🚌",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Estilos CSS personalizados
st.markdown("""
    <style>
    .main {
        background-color: #f8f9fa;
    }
    .stButton>button {
        width: 100%;
        background-color: #007bff;
        color: white;
        border-radius: 8px;
        padding: 0.5rem;
        font-weight: 600;
    }
    .stButton>button:hover {
        background-color: #0056b3;
        border: 1px solid #0056b3;
    }
    .success-box {
        padding: 1rem;
        border-radius: 8px;
        background-color: #d4edda;
        color: #155724;
        border: 1px solid #c3e6cb;
    }
    .info-box {
        padding: 1rem;
        border-radius: 8px;
        background-color: #e2e3e5;
        color: #383d41;
        border: 1px solid #d6d8db;
    }
    h1 {
        color: #2c3e50;
    }
    </style>
""", unsafe_allow_html=True)

# Título y Descripción
st.title("🚌 Validador y Corrector de Transporte")
st.markdown("Validador de archivos de transporte local para entrega al CRTM. Proyecto **Transporte_Validator_197217**.")

# Barra lateral de configuración
with st.sidebar:
    st.header("⚙️ Configuración")
    st.markdown("---")
    
    default_src = r"C:\Users\Administrador\Documents\PROYECTOS IA\CORRECCIONES 197217\CARGA LP MES SIGUIENTE"
    default_out = r"C:\Users\Administrador\Documents\PROYECTOS IA\CORRECCIONES 197217\LP CORREGIDOS"
    default_rep = r"C:\Users\Administrador\Documents\PROYECTOS IA\CORRECCIONES 197217\INFORME"

    src_dir = st.text_input("Carpeta Origen (Importación)", value=default_src)
    out_dir = st.text_input("Carpeta Destino (Corregidos)", value=default_out)
    rep_dir = st.text_input("Carpeta Informes", value=default_rep)
    
    st.markdown("---")
    st.markdown("### ℹ️ Estado del Sistema")
    if os.path.exists(src_dir):
        st.success("✅ Origen detectado")
    else:
        st.error("❌ Origen no encontrado")

# Área Principal

# Instanciar validador (solo para escanear inicialmente)
validator = TransportValidator(src_dir, out_dir, rep_dir)

col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("📁 Archivos Detectados")
    if os.path.exists(src_dir):
        files = validator.scan_files()
        if files:
            files_df = [{"Archivo": f, "Tipo": "Urbano" if "URCM" in f else "Sierra" if "VCM-103" in f else "Otro"} for f in files]
            st.dataframe(files_df, use_container_width=True)
            st.info(f"Se han encontrado **{len(files)}** archivos CSV para procesar.")
        else:
            st.warning("No se encontraron archivos .csv en la carpeta de origen.")
    else:
        st.error("Verifique la ruta de origen en la barra lateral.")

with col2:
    st.subheader("🛠️ Acciones")
    st.write("Presione el botón para iniciar el proceso de validación y corrección automática.")
    
    if st.button("🚀 Validar y Corregir", type="primary"):
        if not os.path.exists(src_dir):
            st.error("No se puede iniciar: Ruta de origen inválida.")
        else:
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            # Capturar logs redirigiendo stdout o usando la lista del validador
            # Modificamos la instancia para el proceso real
            
            status_text.text("Iniciando validación...")
            # Limpiar logs previos
            validator.log_entries = []
            
            # Limpiar archivos de debug previos para evitar mezclar datos de ejecuciones anteriores
            debug_files = ["_debug_sierra_before.csv", "_debug_sierra_after.csv"]
            for f in debug_files:
                p = os.path.join(rep_dir, f)
                if os.path.exists(p):
                    try:
                        os.remove(p)
                    except:
                        pass
            
            # Ejecutar
            try:
                count = validator.run_validation()
                
                # --- CRITICAL: CLEAR CACHE TO REFRESH CHARTS ---
                # Since we just updated the files, the cached loader must be reset
                st.cache_data.clear()
                
                progress_bar.progress(100)
                status_text.text("¡Procesamiento completado!")
                st.balloons()
                
                st.balloons()
                
                st.markdown('<div class="success-box">✅ Proceso finalizado exitosamente.</div>', unsafe_allow_html=True)
                st.write(f"Se procesaron **{count}** archivos correctamente.")
                st.info("Los gráficos y tablas se han actualizado con los nuevos datos.")

            except Exception as e:
                st.error(f"Ocurrió un error crítico: {str(e)}")

# --- VISUALIZATION SECTION --- (Moved outside columns for full width)
# --- VISUALIZATION SECTION ---
st.markdown("---")
st.subheader("📊 Análisis Visual")

# 1. Comparison (Independent - Reads from stored debug CSVs)
debug_before_path = os.path.join(rep_dir, "_debug_sierra_before.csv")
debug_after_path = os.path.join(rep_dir, "_debug_sierra_after.csv")

if os.path.exists(debug_before_path) and os.path.exists(debug_after_path):
    st.markdown("### 🔎 Comparativa: Sublínea 197217 (Sierra)")
    st.info("Verificación de la regla de agregación (Unificación de tramos).")
    
    try:
        df_before = pd.read_csv(debug_before_path, sep=';', encoding='latin-1', dtype=str)
        df_after = pd.read_csv(debug_after_path, sep=';', encoding='latin-1', dtype=str)
        
        tab1, tab2 = st.tabs(["🔴 Antes (Original)", "🟢 Después (Corregido)"])
        
        with tab1:
            st.write("Datos originales (filas divididas):")
            st.dataframe(df_before, use_container_width=True)
        
        with tab2:
            st.write("Datos corregidos (filas unificadas y sumadas):")
            st.dataframe(df_after, use_container_width=True)
    except Exception as e:
        st.error(f"Error al cargar datos de comparativa: {e}")

# 2. Interactive Charts (Independent - Reads from OUTPUT folder)
st.markdown("### 📈 Análisis de Tendencias (Datos Corregidos Finales)")

@st.cache_data
def load_corrected_data(folder_path):
    all_data = []
    if not os.path.exists(folder_path):
        return pd.DataFrame()
        
    for filename in os.listdir(folder_path):
        if filename.endswith(".csv"):
            file_path = os.path.join(folder_path, filename)
            try:
                # Read strictly as string first to avoid type inference issues
                df = pd.read_csv(file_path, sep=';', encoding='latin-1', dtype=str)
                all_data.append(df)
            except Exception as e:
                # Silently skip bad files or log? St.warning inside cache might be weird.
                pass
                
    if all_data:
        return pd.concat(all_data, ignore_index=True)
    return pd.DataFrame()

# Load data independently of the "Run" button state
# Uses 'out_dir' from sidebar configuration
df_chart = load_corrected_data(out_dir)

if not df_chart.empty:
    # --- Data Cleaning (Strict Typing) ---
    # Ensure columns exist before processing
    if 'idconce' not in df_chart.columns:
        df_chart['idconce'] = "Desconocido"
    if 'sentido' not in df_chart.columns:
        df_chart['sentido'] = "0"
        
    # Standardize Filter Columns
    df_chart['idconce'] = df_chart['idconce'].fillna("").astype(str).str.strip()
    # Normalize 'sentido': strip, remove .0, empty -> 0
    df_chart['sentido'] = df_chart['sentido'].fillna("0").astype(str).str.replace(r'\.0$', '', regex=True).str.strip()
    
    # Standardize Metric Columns (Comma to dot, then float)
    for col in ['kmtsreal', 'longkms', 'nexpedi']:
        if col in df_chart.columns:
            df_chart[col] = pd.to_numeric(
                df_chart[col].astype(str).str.replace(',', '.'), 
                errors='coerce'
            ).fillna(0)
        else:
            df_chart[col] = 0.0

    # --- Filters UI ---
    st.caption(f"Visualizando datos desde: `{out_dir}` ({len(df_chart)} registros totales)")
    
    col_filters = st.columns(3)
    
    with col_filters[0]:
        # Concession filter
        unique_concs = sorted(df_chart['idconce'].unique().tolist())
        # Default: Select All
        selected_concs = st.multiselect("Filtrar por Concesión:", unique_concs, default=unique_concs)
    
    with col_filters[1]:
        # Direction filter
        unique_dirs = sorted(df_chart['sentido'].unique().tolist())
        # Default: Select All
        selected_dir = st.multiselect("Filtrar por Sentido:", unique_dirs, default=unique_dirs)
            
    with col_filters[2]:
        # Metric selector
        metric_options = {'Kilómetros Reales': 'kmtsreal', 'Longitud Teórica': 'longkms', 'Expediciones': 'nexpedi'}
        selected_metric_label = st.selectbox("Métrica a Visualizar:", list(metric_options.keys()))
        selected_metric = metric_options[selected_metric_label]

    # --- Boolean Mask Logic ---
    # If selection is empty list [], treat as "Select None" (empty chart) in strict logic, 
    # but user wants robustnes. But multiselect empty usually means nothing selected.
    
    mask = pd.Series(True, index=df_chart.index)
    
    # Apply Concession Filter
    if selected_concs:
        mask &= df_chart['idconce'].isin(selected_concs)
    else:
        # If user explicitly unchecks all, show nothing? Or show all?
        # Standard: Unchecked all = Show nothing.
        mask &= False 

    # Apply Direction Filter
    if selected_dir:
        mask &= df_chart['sentido'].isin(selected_dir)
    else:
        mask &= False

    df_filtered = df_chart[mask]
    
    # --- Render Chart ---
    import plotly.express as px
    
    if not df_filtered.empty and 'dia' in df_filtered.columns:
        # Aggregation of numeric metric by Day and Concession
        chart_data = df_filtered.groupby(['dia', 'idconce'])[selected_metric].sum().reset_index()
        
        fig = px.bar(chart_data, x='dia', y=selected_metric, color='idconce', 
                     title=f"Evolución diaria de {selected_metric_label} por Concesión",
                     labels={'dia': 'Día del mes', selected_metric: selected_metric_label, 'idconce': 'Concesión'},
                     hover_data={selected_metric: ':.2f'})
        
        st.plotly_chart(fig, use_container_width=True)
    elif df_chart.empty:
        st.info("No se han encontrado datos procesados en la carpeta de destino o los archivos están vacíos.")
    else:
        st.warning("No hay datos para los filtros seleccionados.")

    # --- Summary & Consistency Check Section (Fixed) ---
    st.markdown("---")
    # 3-Column Layout: Summary | Night Checks | Service Days Audit
    # Ratios optimized to fill whitespace: 20% | 45% | 35%
    col_summary, col_check, col_days = st.columns([0.2, 0.45, 0.35])
    
    with col_summary:
        st.markdown("### 📋 Resumen Global")
        if 'idconce' in df_chart.columns:
            summary_cols = ['idconce']
            if 'kmtsreal' in df_chart.columns: summary_cols.append('kmtsreal')
            if 'nexpedi' in df_chart.columns: summary_cols.append('nexpedi')
            
            summary_df = df_chart[summary_cols].groupby('idconce').sum().reset_index()
            # Rename for display
            summary_df.columns = ['Concesión', 'Kms Reales', 'Expediciones']
            
            st.dataframe(
                summary_df.style.format({'Kms Reales': '{:,.2f}', 'Expediciones': '{:,.0f}'}),
                use_container_width=True, # Fit column width
                hide_index=True
            )
        else:
            st.info("Sin datos para resumen.")

    with col_check:
        st.markdown("### 🌙 Validación Nocturnas")
        # Logic: Filter Lines starting with 'N' in 'nulinuser'
        if 'nulinuser' in df_chart.columns and 'dia' in df_chart.columns:
            try:
                # We need full dates to find the "Weekday"
                # Assuming 'anio' and 'mes' are in the DF (standard cols)
                if 'anio' in df_chart.columns and 'mes' in df_chart.columns:
                     # Create temporary date column
                     # Use safe conversion
                     temp_df = df_chart.copy()
                     temp_df['full_date'] = pd.to_datetime(
                         temp_df['anio'].astype(str) + "-" + 
                         temp_df['mes'].astype(str).str.zfill(2) + "-" + 
                         temp_df['dia'].astype(str).str.zfill(2), 
                         errors='coerce'
                     )
                     
                     # Filter valid dates & Night Lines
                     night_mask = temp_df['nulinuser'].astype(str).str.startswith('N')
                     df_night = temp_df[night_mask].copy()
                     
                     if not df_night.empty:
                         # Find Last Date present in the data (Max date)
                         last_date = df_night['full_date'].max()
                         
                         if pd.notnull(last_date):
                             # Determine weekday (0=Mon, ... 5=Sat, 6=Sun)
                             target_weekday = last_date.weekday()
                             target_month = last_date.month
                             
                             # Dictionary for Spanish Weekdays
                             dias_semana = {0:"Lunes", 1:"Martes", 2:"Miércoles", 3:"Jueves", 4:"Viernes", 5:"Sábado", 6:"Domingo"}
                             nombre_dia = dias_semana.get(target_weekday, "Día")
                             
                             # Filter: Same Month AND Same Weekday
                             comparison_mask = (
                                 (df_night['full_date'].dt.month == target_month) & 
                                 (df_night['full_date'].dt.weekday == target_weekday)
                             )
                             df_comparison = df_night[comparison_mask]
                             
                             if not df_comparison.empty:
                                 # Pivot: Index=Line, Columns=Day, Values=nexpedi
                                 pivot_table = df_comparison.pivot_table(
                                     index='nulinuser', 
                                     columns='dia', 
                                     values='nexpedi', 
                                     aggfunc='sum'
                                 ).fillna(0)
                                 
                                 st.info(f"Comparativa: Último día ({last_date.strftime('%d/%m')}) vs otros {nombre_dia}s.")
                                 st.dataframe(pivot_table, use_container_width=True) 
                             else:
                                 st.warning("No se encontraron días comparables.")
                         else:
                             st.warning("No se pudo determinar la última fecha.")
                     else:
                         st.info("No se detectaron líneas nocturnas ('N...').")
                else:
                    st.warning("Faltan columnas de fecha.")
            except Exception as e:
                st.error(f"Error: {e}")
        else:
             st.info("Falta 'nulinuser'.")

    with col_days:
        import base64
        try:
            import matplotlib.pyplot as plt
            matplotlib_available = True
        except ImportError:
            matplotlib_available = False
            # We will show a warning later or just use text fallback silently to avoid clutter
        
        # Paths
        guide_md = os.path.join(os.path.dirname(src_dir), "dias_operativos.md")
        guide_png = os.path.join(os.path.dirname(src_dir), "dias_operativos_gen.png") # Generated
        
        # 1. AUTO-GENERATION: If .md exists, regenerate .png to ensure it matches
        # only if matplotlib is installed
        if os.path.exists(guide_md) and matplotlib_available:
            try:
                with open(guide_md, "r", encoding="utf-8") as f:
                    content = f.read()
                
                # Setup Figure
                lines = content.split('\n')
                fig_height = max(1, len(lines) * 0.3)
                fig, ax = plt.subplots(figsize=(6, fig_height))
                ax.axis('off')
                
                # Render text
                # We use a monospace font for basic alignment preservation
                ax.text(0.01, 0.99, content, 
                        transform=ax.transAxes, 
                        fontsize=10, 
                        verticalalignment='top', 
                        fontfamily='monospace')
                
                # Save
                plt.savefig(guide_png, bbox_inches='tight', dpi=100)
                plt.close(fig)
            except Exception as e:
                # If generation fails, we might just fallback
                pass
        
        if not matplotlib_available and os.path.exists(guide_md):
             st.caption("⚠️ Instala 'matplotlib' para ver la guía como imagen.")

        # 2. LOAD IMAGE (Priority: Generated > Manual .png > None)
        # We check the generated one first
        final_img_path = None
        if os.path.exists(guide_png):
            final_img_path = guide_png
        elif os.path.exists(os.path.join(os.path.dirname(src_dir), "dias_operativos.png")):
            final_img_path = os.path.join(os.path.dirname(src_dir), "dias_operativos.png")
            
        if final_img_path:
            try:
                with open(final_img_path, "rb") as image_file:
                    encoded_string = base64.b64encode(image_file.read()).decode()
                
                # Custom CSS Tooltip for Image
                tooltip_html = f"""
                <style>
                .tooltip {{
                  position: relative;
                  display: inline-block;
                  cursor: help;
                  border-bottom: 1px dotted black;
                }}
                .tooltip .tooltiptext {{
                  visibility: hidden;
                  width: 500px;
                  background-color: white;
                  color: #000;
                  text-align: center;
                  border-radius: 6px;
                  padding: 10px;
                  position: absolute;
                  z-index: 999;
                  bottom: 125%;
                  left: 50%;
                  margin-left: -250px;
                  opacity: 0;
                  transition: opacity 0.3s;
                  box-shadow: 0 4px 8px 0 rgba(0,0,0,0.2);
                  border: 1px solid #ccc;
                }}
                .tooltip:hover .tooltiptext {{
                  visibility: visible;
                  opacity: 1;
                }}
                </style>
                <h3>📅 Días Operativos 
                    <div class="tooltip">❓
                        <span class="tooltiptext">
                            <img src="data:image/png;base64,{encoded_string}" style="width:100%; border-radius:4px;">
                        </span>
                    </div>
                </h3>
                """
                st.markdown(tooltip_html, unsafe_allow_html=True)
                
            except Exception as e:
                st.error(f"Error cargando imagen guía: {e}")
                st.markdown("### 📅 Días Operativos")
        else:
             # Fallback: Just Text if Image Gen failed and no manual image
             md_content = "ℹ️ Crea 'dias_operativos.md' en la raíz."
             if os.path.exists(guide_md):
                 try:
                     with open(guide_md, "r", encoding="utf-8") as f: md_content = f.read()
                 except: pass
             st.markdown("### 📅 Días Operativos", help=md_content)
        
        if 'idconce' in df_chart.columns and 'nulinuser' in df_chart.columns and 'dia' in df_chart.columns:
            # 1. Filter by Concession (User Request)
            concessions = sorted(df_chart['idconce'].unique().tolist())
            selected_conc_audit = st.selectbox("Selecciona Concesión:", concessions, key="audit_conc")
            
            # 2. Filter Data
            df_audit = df_chart[df_chart['idconce'] == selected_conc_audit]
            
            if not df_audit.empty:
                # 3. Group by Line -> Count Unique Days
                # We count distinct 'dia' values where there is at least one record
                days_audit = df_audit.groupby('nulinuser')['dia'].nunique().reset_index()
                days_audit.columns = ['Línea', 'Días con Servicio']
                
                # Sort naturally
                days_audit = days_audit.sort_values('Línea')
                
                # Display
                st.dataframe(
                    days_audit,
                    use_container_width=True,
                    hide_index=True,
                    height=300 # Limit height to align with neighbors
                )
            else:
                st.warning("Sin datos para esta concesión.")
        else:
            st.info("Faltan datos necesarios (Línea/Día).")

else:
    st.info("No se detectaron datos corregidos disponibles para visualizar. Ejecute 'Validar y Corregir' primero.")

# Sección de Reportes / Logs
st.markdown("---")
st.subheader("📝 Reporte de Actividad (Log)")

if validator.log_entries:
    log_text = "\n".join(validator.log_entries)
    st.text_area("Detalle de ejecución:", value=log_text, height=300)
    
    # Opción para descargar log
    st.download_button(
        label="Descargar Log",
        data=log_text,
        file_name=f"log_validacion_{int(time.time())}.txt",
        mime="text/plain"
    )
else:
    st.write("No hay actividad reciente para mostrar.")

# Footer
st.markdown("---")
st.markdown("*Desarrollado para Transporte_Validator_197217*")
