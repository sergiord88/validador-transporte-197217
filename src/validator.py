
import os
import pandas as pd
import shutil
from datetime import datetime

class TransportValidator:
    def __init__(self, source_dir, output_dir, report_dir):
        self.source_dir = source_dir
        self.output_dir = output_dir
        self.report_dir = report_dir
        
        # Ensure directories exist
        os.makedirs(self.output_dir, exist_ok=True)
        os.makedirs(self.report_dir, exist_ok=True)
        
        self.log_entries = []
        self.debug_data = {
            'sierra_before': None,
            'sierra_after': None,
            'sierra_full_processed': None,
            'all_processed_data': [] # List to store all DFs for unified chart
        }

    def log(self, message):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.log_entries.append(f"[{timestamp}] {message}")
        print(message)

    def scan_files(self):
        files = [f for f in os.listdir(self.source_dir) if f.endswith(".csv")]
        self.log(f"Se encontraron {len(files)} archivos CSV en {self.source_dir}")
        return files

    def run_validation(self):
        files = self.scan_files()
        processed_count = 0
        
        # Reset debug data on new run
        self.debug_data['all_processed_data'] = [] 
        
        for filename in files:
            source_path = os.path.join(self.source_dir, filename)
            output_path = os.path.join(self.output_dir, filename)
            
            # --- Specific Logic Branches ---
            if "URCM-014" in filename or "URCM-148" in filename: 
                # Specific urban corrections
                self.process_urban(filename, source_path, output_path)
                processed_count += 1
                
            elif "VCM-103" in filename:
                # Specific Sierra corrections (only Programados _PR)
                if "_PR" in filename or "-PR" in filename or "_PR_" in filename: 
                    self.process_sierra(filename, source_path, output_path)
                    processed_count += 1
                else:
                    self.process_generic(filename, source_path, output_path, "VCM-103 Refuerzo/Otro")
                    processed_count += 1

            # --- Generic Logic for ALL other known concessions ---
            # List from Documentación.md: VCM-302, VCM-202, VCM-203, VCM-607, VCM701, VCM-102
            # We treat them as generic files: copy + capture data for charts
            elif any(c in filename for c in ["VCM-302", "VCM-202", "VCM-203", "VCM-607", "VCM701", "VCM-102"]):
                 self.process_generic(filename, source_path, output_path, "Concesión Estándar")
                 processed_count += 1
                 
            else:
                self.log(f"El archivo {filename} no coincide con ninguna concesión conocida. Se copia tal cual.")
                shutil.copy2(source_path, output_path)
                # Should we visualize unknown files? Maybe if they look like CSVs with commas?
                # Safest to try generic process if it has relevant columns to avoid crashing chart.
                try:
                    df = pd.read_csv(source_path, sep=';', encoding='latin-1')
                    if 'idconce' in df.columns and 'kmtsreal' in df.columns:
                        self.debug_data['all_processed_data'].append(df.copy())
                except:
                     pass
                
        self.generate_report()
        return processed_count

    def process_generic(self, filename, source_path, output_path, label):
        """
        Generic processing for files that don't need specific corrections 
        but need to be visualized and copied to output.
        """
        self.log(f"Procesando archivo ({label}): {filename}")
        try:
            df = pd.read_csv(source_path, sep=';', encoding='latin-1', dtype=str)
            
            # Ensure numeric formatting for visualization (standardizing decimal separator for the stored DF)
            # Note: We don't change the OUTPUT file content, just the captured data for visualization.
            # actually, if we want to visualize it properly, we might want to store a copy with updated types
            # but usually we just append the raw-ish DF and let app.py handle conversion.
            # However, for consistency, let's just append the DF.
            
            self.debug_data['all_processed_data'].append(df.copy())
            
            # Copy file to output (No changes required for these files)
            # We use to_csv to ensure consistency? Or just copy?
            # User said "El resultado... generación de los mismo ficheros pero corregidos".
            # If no validation rules apply, copying exactly is safer to preserve formatting.
            shutil.copy2(source_path, output_path)
            self.log(f"Archivo copiado a {output_path}")
            
        except Exception as e:
            self.log(f"Error procesando {filename}: {str(e)}")
            shutil.copy2(source_path, output_path) # Fallback copy

    def process_urban(self, filename, source_path, output_path):
        self.log(f"Procesando archivo Urbano: {filename}")
        try:
            # Read with semi-colon separator as per standard transportation files in this context
            df = pd.read_csv(source_path, sep=';', encoding='latin-1', dtype=str) 
            # Using dtype=str to preserve formatting like leading zeros if any, though numeric operations might need conversion later.
            # Urban rules are just replacement: "URBANOS URCM - 014" -> "URCM-014"
            
            if 'idconce' in df.columns:
                # Updated per "Reglas.md" change
                replacements = {
                    "URBANO URCM - 014": "URCM-014",
                    "URBANO URCM - 148": "URCM-148"
                }
                
                initial_audit = df['idconce'].value_counts().to_dict()
                
                # Apply replacement
                df['idconce'] = df['idconce'].replace(replacements)
                
                final_audit = df['idconce'].value_counts().to_dict()
                
                changes = False
                for k, v in replacements.items():
                    if k in initial_audit:
                        self.log(f"  - Reemplazado '{k}' en {initial_audit[k]} filas.")
                        changes = True
                
                if not changes:
                    self.log("  - No se encontraron cadenas validables en 'idconce'.")
            else:
                self.log("  - Columna 'idconce' no encontrada.")

            # Capture for visualization
            self.debug_data['all_processed_data'].append(df.copy())

            df.to_csv(output_path, sep=';', index=False, encoding='latin-1')
            self.log(f"Archivo corregido guardado en {output_path}")
            
        except Exception as e:
            self.log(f"Error procesando {filename}: {str(e)}")

    def process_sierra(self, filename, source_path, output_path):
        self.log(f"Procesando archivo Sierra (Programado): {filename}")
        try:
            # Logic from Script.md
            
            # 1. Load Data
            df = pd.read_csv(source_path, sep=';', encoding='latin-1') 
            
            # Capture original column order
            original_columns = df.columns.tolist()
            
            # New Step: Check for 'totviaje'
            totviaje_created = False
            if "totviaje" not in df.columns:
                self.log("  - Falta la columna 'totviaje'. Creando con 0.")
                df["totviaje"] = 0
                totviaje_created = True
            
            # Theoretical Data (Hardcoded from Script.md)
            data_teorico1 = "VCM-103;8197;197;197217;C/p de Redueña 15 min antes;2;6.50"
            data_teorico2 = "VCM-103;8197;197;197217;C/p de Redueña 15 min antes;2;56.40"
            data_teorico_real = "VCM-103;8197;197;197217;C/p de Redueña 15 min antes;2;62.90"
            
            columnas = ["idconce", "nulinges", "nulinuser", "idsublinea", "denominasub", "sentido", "longkms"]
            
            df_teorico1 = pd.DataFrame([data_teorico1.split(";")], columns=columnas)
            df_teorico2 = pd.DataFrame([data_teorico2.split(";")], columns=columnas)
            # 2. Define Numeric Columns to Sum
            # longkms must be summed to merge segments (6.50 + 56.40 -> 62.90)
            cols_numeric = ["longkms", "nexpedi", "kmtsreal", "totviaje"]
            
            # Convert numeric columns
            for col in cols_numeric:
                if col in df.columns:
                    # Clean strings (replace ',' with '.', handle whitespace)
                    # Force .astype(str) because even with dtype=str, NaNs might be floats, or pandas might infer mixed types
                    df[col] = pd.to_numeric(df[col].astype(str).str.replace(',', '.').str.strip(), errors='coerce').fillna(0)

            # 3. Define Grouping Columns (All NON-numeric columns)
            # This ensures we group by Date (anio, mes, dia), Line (idconce, nulinges...), etc.
            # Exclude numeric cols from keys.
            columnas_a_agrupar = [col for col in df.columns if col not in cols_numeric]
            
            self.log(f"  - Agrupando por {len(columnas_a_agrupar)} columnas. Sumando {cols_numeric}.")
            
            # 4. Perform Aggregation
            rows_before = len(df)
            
            # --- CAPTURE DATA FOR VISUALIZATION (Before) ---
            # Capture idsublinea 197217 rows before aggregation
            if 'idsublinea' in df.columns:
                before_df = df[df['idsublinea'] == '197217'].copy()
                self.debug_data['sierra_before'] = before_df
                # Persist for UI stability
                debug_path_before = os.path.join(self.report_dir, "_debug_sierra_before.csv")
                before_df.to_csv(debug_path_before, index=False, sep=';', encoding='latin-1')
            
            grupo = df.groupby(columnas_a_agrupar)[cols_numeric].sum().reset_index()
            rows_after = len(grupo)
            
            self.log(f"  - Se agregaron {rows_before} filas en {rows_after} filas (se unificaron {rows_before - rows_after} segmentos divididos).")
            
            # 4.5 Applying specific fix: Force longkms to 62.90 for 197217
            # "la columna longkms debe ser siempre la suma de ambos recorridos 62.90"
            if 'idsublinea' in grupo.columns and 'longkms' in grupo.columns:
                mask_197217 = grupo['idsublinea'] == '197217'
                if mask_197217.any():
                    grupo.loc[mask_197217, 'longkms'] = 62.90
                    self.log(f"  - Se forzó 'longkms' a 62.90 para {mask_197217.sum()} filas de sublínea 197217.")
            
            # 5. Formatting Output
            if "longkms" in grupo.columns:
                grupo["longkms"] = grupo["longkms"].apply(lambda x: f'{x:.2f}' if pd.notnull(x) else x)
            if "kmtsreal" in grupo.columns:
                grupo["kmtsreal"] = grupo["kmtsreal"].apply(lambda x: f'{x:.2f}' if pd.notnull(x) else x)
            
            # Ensure dates are zero-padded string 02d
            for date_col in ["mes", "dia"]:
                if date_col in grupo.columns:
                     try:
                         grupo[date_col] = pd.to_numeric(grupo[date_col], errors='coerce').fillna(0).astype(int).apply(lambda x: f'{x:02d}')
                     except:
                         pass 

            # New Step: Remove 'totviaje' if created artificially
            if totviaje_created and "totviaje" in grupo.columns:
                grupo = grupo.drop(columns=["totviaje"])
                self.log("  - Se eliminó la columna temporal 'totviaje'.")

            # Final Reorder to match original columns
            final_columns = [col for col in original_columns if col in grupo.columns]
            grupo = grupo[final_columns]
            
            # --- CAPTURE DATA FOR VISUALIZATION (After) ---
            # Now capturing after reordering so UI matches the file
            if 'idsublinea' in grupo.columns:
                 after_df = grupo[grupo['idsublinea'] == '197217'].copy()
                 self.debug_data['sierra_after'] = after_df
                 # Persist for UI stability
                 debug_path_after = os.path.join(self.report_dir, "_debug_sierra_after.csv")
                 after_df.to_csv(debug_path_after, index=False, sep=';', encoding='latin-1')

                 self.debug_data['sierra_full_processed'] = grupo.copy() # Compatible with old key
                 self.debug_data['all_processed_data'].append(grupo.copy()) # Append to full list

            # Convert all to string for final CSV consistent output
            grupo = grupo.map(str)
            
            # Save
            grupo.to_csv(output_path, index=False, sep=';', encoding='latin-1')
            self.log(f"Archivo Sierra procesado guardado en {output_path}")

        except Exception as e:
            self.log(f"Error procesando archivo Sierra {filename}: {str(e)}")

    def generate_report(self):
        report_path = os.path.join(self.report_dir, "reporte_validacion.txt")
        with open(report_path, "a") as f: # Append mode to keep history? Or write new? User asked for "Reporte de estado". I'll append a session block.
            f.write(f"\n\n--- Session: {datetime.now()} ---\n")
            for entry in self.log_entries:
                f.write(entry + "\n")
        self.log(f"Informe guardado en {report_path}")

if __name__ == "__main__":
    # Test execution
    src = r"C:\Users\Administrador\Documents\PROYECTOS IA\CORRECCIONES 197217\CARGA LP MES SIGUIENTE"
    out = r"C:\Users\Administrador\Documents\PROYECTOS IA\CORRECCIONES 197217\LP CORREGIDOS"
    report = r"C:\Users\Administrador\Documents\PROYECTOS IA\CORRECCIONES 197217\INFORME"
    
    validator = TransportValidator(src, out, report)
    validator.run_validation()
