El sistema identificará los ficheros por su nombre o contenido antes de aplicar las reglas:

Grupo Urbanos: Archivos relacionados con URCM-014 y URCM-148.

Grupo Sierra: Archivo VCM-103.

Condición específica: Solo se procesará el fichero de servicios programados. Se debe ignorar el de refuerzos programados para la corrección del script.

2. Reglas de Transformación (Correcciones Directas)
Para los ficheros Urbanos, el agente de ejecución realizará una búsqueda y reemplazo en la columna idconce: | Valor Original | Valor Corregido (Destino CRTM) | | :--- | :--- | | URBANO URCM - 014 | URCM-014 | | URBANO URCM - 148 | URCM-148 |

3. Lógica de Agregación (Sierra)
Archivo: VCM-103 (Servicios Programados).

Acción: El agente debe identificar las sublineas divididas (ej. idsublinea 197217) y unificarlas.
- Agrupación: Por todas las columnas de metadatos (fecha, línea, sentido, etc.) EXCEPTO `longkms`.
- Suma: `longkms` (para sumar los tramos teóricos), `nexpedi`, `kmtsreal`.
- Resultado: Una única fila por expedición con la longitud total sumada.

El resultado de la herramienta será la generación de los mismo ficheros pero corregidos en la ruta (cc:\Users\Administrador\Documents\PROYECTOS IA\CORRECCIONES 197217\LP CORREGIDOS) y un informe de las acciones tomadas en la ruta (cc:\Users\Administrador\Documents\PROYECTOS IA\CORRECCIONES 197217\INFORME)