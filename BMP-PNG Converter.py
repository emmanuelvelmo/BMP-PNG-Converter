import pathlib # Manejo moderno de rutas de archivos y directorios
import cv2 # OpenCV: lectura y escritura de imágenes
import shutil # Copia y eliminación de archivos y directorios

# VARIABLES
extensiones_lista = ['bmp', 'png'] # Lista de formatos de imagen soportados
directorio_entrada = ""
opcion_usuario = 0
ruta_script = pathlib.Path(__file__).parent # Directorio del script
ruta_respaldo = ruta_script / "temp_imgs" # Carpeta de respaldo temporal
archivo_registro = ruta_respaldo / "paths.txt" # Archivo de registro de respaldo
sufijo_mejorado = "_x" # Sufijo que añade Gigapixel AI a las imágenes mejoradas

# FUNCIONES
# Elimina el archivo original y renombra la copia con sufijo "_x" sin ese sufijo
def renombrar_archivo(ruta_original, ruta_copia):
    # Eliminar archivo original
    ruta_original.unlink()
    
    # Renombrar copia eliminando el sufijo "_x"
    ruta_copia.rename(ruta_original)

# Recorre el directorio buscando pares "archivo.ext" y "archivo_x.ext" para renombrar
def renombrar_directorio_imagenes():
    global extensiones_lista, ruta_respaldo, sufijo_mejorado
    
    # Mostrar separador visual para inicio de resultados
    print("-" * 36)
    
    cont_archivos = 0 # Contador de archivos renombrados
    
    # Procesar recursivamente cada imagen en el directorio de respaldo
    for extension_val in extensiones_lista:
        for archivo_dir in ruta_respaldo.rglob(f'*.{extension_val}'):
            if archivo_dir.is_file():
                # Detectar sufijo "_x" antes de la extensión
                nombre_base = archivo_dir.stem
                
                # Verificar si el nombre termina con "_x"
                if nombre_base.endswith(sufijo_mejorado):
                    # Construir ruta del archivo original sin sufijo
                    ruta_original = archivo_dir.parent / f"{nombre_base[:-len(sufijo_mejorado)]}{archivo_dir.suffix}"
                    
                    # Verificar que exista el archivo original
                    if ruta_original.is_file():
                        # Eliminar original y renombrar copia
                        renombrar_archivo(ruta_original, archivo_dir)
                        
                        # Mostrar archivo procesado
                        print(str(ruta_original))
                        
                        cont_archivos += 1 # Aumentar el contador de archivos
    
    # En caso de no procesar ninguna imagen
    if cont_archivos == 0:
        print("No files renamed")
    
    # Mostrar separador final
    print("-" * 36 + "\n")

# Convierte imágenes BMP a PNG o PNG a BMP sin compresión manteniendo estructura de carpetas
def convertir_directorio_imagenes():
    global extensiones_lista, directorio_entrada
    
    # Mostrar separador visual para inicio de resultados
    print("-" * 36)
    
    cont_archivos = 0 # Contador de archivos convertidos
    
    # Procesar recursivamente cada imagen en el directorio
    for archivo_dir in pathlib.Path(directorio_entrada).rglob('*'):
        if archivo_dir.is_file():
            # Obtener extensión en minúsculas sin punto
            extension_val = archivo_dir.suffix.lower().lstrip('.')
            
            # Saltar archivos que no sean bmp ni png
            if extension_val not in extensiones_lista:
                continue
            
            # Cargar imagen desde archivo usando OpenCV
            imagen_val = cv2.imread(str(archivo_dir))
            
            # Verificar que la imagen se cargó correctamente
            if imagen_val is None:
                continue
            
            # Determinar extensión de salida según la extensión actual
            if extension_val == 'bmp':
                extension_salida = '.png' # BMP -> PNG
                
                # Guardar imagen en formato PNG con compresión cero
                cv2.imwrite(
                    str(archivo_dir.with_suffix(extension_salida)),
                    imagen_val,
                    [cv2.IMWRITE_PNG_COMPRESSION, 0]
                )
            else:
                extension_salida = '.bmp' # PNG -> BMP
                
                # Guardar imagen en formato BMP sin compresión
                cv2.imwrite(
                    str(archivo_dir.with_suffix(extension_salida)),
                    imagen_val,
                    [cv2.IMWRITE_BMP_COMPRESSION, 0]
                )
            
            # Eliminar archivo original
            archivo_dir.unlink()
            
            # Mostrar archivo procesado
            print(str(archivo_dir.with_suffix(extension_salida)))
            
            cont_archivos += 1 # Aumentar el contador de archivos
    
    # En caso de no procesar ninguna imagen
    if cont_archivos == 0:
        print("No images processed")
    
    # Mostrar separador final
    print("-" * 36 + "\n")

# Copia imagen al respaldo y registra nombre destino y ruta original completa
def respaldar_imagen(archivo_dir):
    # Generar nombre de destino evitando colisiones
    ruta_destino_imagen = ruta_respaldo / archivo_dir.name
    
    # Añadir sufijo numérico si el archivo ya existe en destino
    contador_val = 1
    
    while ruta_destino_imagen.exists():
        ruta_destino_imagen = ruta_respaldo / f"{archivo_dir.stem} ({contador_val}){archivo_dir.suffix}"
        contador_val += 1
    
    # Copiar imagen al respaldo
    shutil.copy2(archivo_dir, ruta_destino_imagen)
    
    # Registrar nombre destino y ruta original completa
    return f"{ruta_destino_imagen.name}\t{archivo_dir}\n"

# Recorre el directorio respaldando imágenes PNG y generando registro
def respaldar_directorio_imagenes():
    global extensiones_lista, directorio_entrada, ruta_respaldo, archivo_registro
    
    # Crear carpeta de respaldo si no existe
    ruta_respaldo.mkdir(parents = True, exist_ok = True)
    
    # Mostrar separador visual para inicio de resultados
    print("-" * 36)
    
    cont_archivos = 0 # Contador de archivos respaldados
    
    # Lista para almacenar líneas de registro
    registro_lineas = []
    
    # Buscar imágenes PNG recursivamente
    for archivo_dir in pathlib.Path(directorio_entrada).rglob('*.png'):
        if archivo_dir.is_file():
            # Respaldar imagen y obtener línea de registro
            registro_lineas.append(respaldar_imagen(archivo_dir))
            
            # Mostrar archivo procesado
            print(str(archivo_dir))
            
            cont_archivos += 1 # Aumentar el contador de archivos
    
    # Añadir líneas de registro al archivo existente sin sobrescribir
    with archivo_registro.open("a", encoding = "utf-8") as archivo_abierto:
        archivo_abierto.writelines(registro_lineas)
    
    # En caso de no procesar ninguna imagen
    if cont_archivos == 0:
        print("No images backed up")
    
    # Mostrar separador final
    print("-" * 36 + "\n")

# Restaura imágenes desde el respaldo a sus rutas originales y elimina la carpeta de respaldo
def restaurar_directorio_imagenes():
    global ruta_respaldo, archivo_registro
    
    # Mostrar separador visual para inicio de resultados
    print("-" * 36)
    
    cont_archivos = 0 # Contador de archivos restaurados
    
    # Verificar que exista el archivo de registro
    if not archivo_registro.is_file():
        print("No paths.txt found")
        
        # Mostrar separador final
        print("-" * 36 + "\n")
        
        return
    
    # Leer líneas del archivo de registro
    registro_lineas = archivo_registro.read_text(encoding = "utf-8").splitlines()
    
    # Restaurar cada imagen registrada
    for linea_val in registro_lineas:
        # Separar campos de la línea
        campos_lista = linea_val.split("\t")
        
        # Saltar líneas mal formadas
        if len(campos_lista) != 2:
            continue
        
        nombre_destino, ruta_original = campos_lista
        
        # Construir ruta de la imagen en respaldo
        ruta_respaldo_imagen = ruta_respaldo / nombre_destino
        
        # Verificar que exista la imagen en respaldo
        if not ruta_respaldo_imagen.is_file():
            print(f"Missing backup image: {nombre_destino}")
            continue
        
        # Construir ruta de destino original
        ruta_destino_original = pathlib.Path(ruta_original)
        
        # Crear directorio destino si no existe
        ruta_destino_original.parent.mkdir(parents = True, exist_ok = True)
        
        # Eliminar original en destino si existe
        if ruta_destino_original.is_file():
            ruta_destino_original.unlink()
        
        # Copiar imagen del respaldo a su ruta original
        shutil.copy2(ruta_respaldo_imagen, ruta_destino_original)
        
        # Mostrar archivo procesado
        print(str(ruta_destino_original))
        
        cont_archivos += 1 # Aumentar el contador de archivos
    
    # En caso de no procesar ninguna imagen
    if cont_archivos == 0:
        print("No images restored")
    
    # Eliminar carpeta de respaldo completa
    shutil.rmtree(ruta_respaldo, ignore_errors = True)
    
    # Mostrar separador final
    print("-" * 36 + "\n")

# PUNTO DE PARTIDA
# Bucle principal del programa
while True:
    # Solicitar opción al usuario
    while True:
        opcion_usuario = input("Enter option ([1] Convert, [2] Backup, [3] Rename, [4] Restore): ").strip()
        
        # Verificar que la opción sea válida
        if opcion_usuario.isdigit():
            opcion_usuario = int(opcion_usuario)
            
            if opcion_usuario in (1, 2, 3, 4):
                break
            else:
                print("Wrong option\n")
        else:
            print("Wrong option\n")
    
    # Ejecutar acción seleccionada según si requiere directorio
    if opcion_usuario in (3, 4):
        # Rename y Restore usan temp_imgs por defecto
        if opcion_usuario == 3:
            renombrar_directorio_imagenes()
        else:
            restaurar_directorio_imagenes()
    else:
        # Solicitar directorio de entrada
        while True:
            directorio_entrada = input("Enter directory: ").strip('"\'')
            
            # Verificar que el directorio exista
            if not pathlib.Path(directorio_entrada).exists():
                print("Wrong directory\n")
            else:
                break
        
        # Ejecutar acción seleccionada
        if opcion_usuario == 1:
            convertir_directorio_imagenes()
        else:
            respaldar_directorio_imagenes()