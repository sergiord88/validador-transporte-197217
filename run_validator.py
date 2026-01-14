import os
import sys

# Add src to path just in case
sys.path.append(os.path.join(os.getcwd(), 'src'))

from validator import TransportValidator

source = r"C:\Users\Administrador\Documents\PROYECTOS IA\CORRECCIONES 197217\CARGA LP MES SIGUIENTE"
output = r"C:\Users\Administrador\Documents\PROYECTOS IA\CORRECCIONES 197217\LP CORREGIDOS"
report = r"C:\Users\Administrador\Documents\PROYECTOS IA\CORRECCIONES 197217\INFORME"

print(f"Running validation...")
print(f"Source: {source}")
print(f"Output: {output}")

validator = TransportValidator(source, output, report)
count = validator.run_validation()

print(f"Validation completed. Processed {count} files.")
