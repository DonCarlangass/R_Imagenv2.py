from PIL import Image, ImageOps
import argparse
import sys
from typing import Optional, Tuple

def validar_dimensiones(ancho_objetivo: Optional[int], alto_objetivo: Optional[int]) -> None:
    """Valida que las dimensiones sean positivas si se proporcionan."""
    if ancho_objetivo is not None and ancho_objetivo <= 0:
        raise ValueError("El ancho debe ser un número entero positivo")
    if alto_objetivo is not None and alto_objetivo <= 0:
        raise ValueError("El alto debe ser un número entero positivo")

def calcular_dimensiones_objetivo(
    ancho_original: int, 
    alto_original: int,
    ancho_objetivo: Optional[int], 
    alto_objetivo: Optional[int]
) -> Tuple[int, int]:
    """
    Calcula las dimensiones objetivo manteniendo la relación de aspecto.
    """
    if ancho_objetivo is not None and alto_objetivo is not None:
        return ancho_objetivo, alto_objetivo
    
    relacion_original = ancho_original / alto_original
    
    if ancho_objetivo is not None:
        return ancho_objetivo, int(ancho_objetivo / relacion_original)
    if alto_objetivo is not None:
        return int(alto_objetivo * relacion_original), alto_objetivo
    
    raise ValueError("Debe proporcionarse al menos el ancho o el alto")

def obtener_color_interactivo() -> Tuple[int, int, int]:
    """Obtiene el color de relleno mediante input interactivo."""
    print("\nConfiguración del color de relleno (valores RGB 0-255):")
    while True:
        try:
            r = int(input("Rojo (0-255): "))
            g = int(input("Verde (0-255): "))
            b = int(input("Azul (0-255): "))
            
            if all(0 <= c <= 255 for c in (r, g, b)):
                return (r, g, b)
            print("Error: Cada valor debe estar entre 0 y 255")
        except ValueError:
            print("Error: Ingrese números enteros válidos")

def redimensionar_con_relacion_aspecto(
    ruta_imagen: str, 
    ruta_salida: str, 
    ancho_objetivo: Optional[int] = None, 
    alto_objetivo: Optional[int] = None, 
    color_relleno: Tuple[int, int, int] = (0, 0, 0)
) -> None:
    """Redimensiona una imagen manteniendo la relación de aspecto."""
    try:
        imagen_original = Image.open(ruta_imagen)
        ancho_original, alto_original = imagen_original.size
        
        validar_dimensiones(ancho_objetivo, alto_objetivo)
        ancho_objetivo, alto_objetivo = calcular_dimensiones_objetivo(
            ancho_original, alto_original, ancho_objetivo, alto_objetivo)
        
        relacion_original = ancho_original / alto_original
        relacion_objetivo = ancho_objetivo / alto_objetivo
        
        if relacion_original > relacion_objetivo:
            nuevo_ancho = ancho_objetivo
            nuevo_alto = int(ancho_objetivo / relacion_original)
            relleno = (0, (alto_objetivo - nuevo_alto) // 2, 0, alto_objetivo - nuevo_alto - (alto_objetivo - nuevo_alto) // 2)
        else:
            nuevo_alto = alto_objetivo
            nuevo_ancho = int(alto_objetivo * relacion_original)
            relleno = ((ancho_objetivo - nuevo_ancho) // 2, 0, ancho_objetivo - nuevo_ancho - (ancho_objetivo - nuevo_ancho) // 2, 0)
        
        imagen_redimensionada = imagen_original.resize((nuevo_ancho, nuevo_alto), Image.LANCZOS)
        imagen_final = ImageOps.expand(imagen_redimensionada, relleno, fill=color_relleno)
        imagen_final.save(ruta_salida)
        print(f"\n✓ Imagen guardada en {ruta_salida} ({ancho_objetivo}x{alto_objetivo})")
    
    except Exception as e:
        print(f"\n✗ Error: {str(e)}", file=sys.stderr)
        sys.exit(1)

def modo_interactivo():
    """Modo interactivo para cuando no se usan argumentos de línea de comandos."""
    print("\nMODO INTERACTIVO")
    print("---------------------")
    
    # Obtener ruta de la imagen
    while True:
        ruta_imagen = input("\nRuta de la imagen a redimensionar: ").strip()
        try:
            Image.open(ruta_imagen)  # Intenta abrir para verificar que existe
            break
        except:
            print("Archivo no encontrado o no es una imagen válida. Intente nuevamente.")
    
    # Mostrar dimensiones originales
    with Image.open(ruta_imagen) as img:
        print(f"\nDimensiones originales: {img.size[0]}x{img.size[1]}")
    
    # Obtener dimensiones objetivo
    print("\nConfiguración de dimensiones (deje vacío para calcular automáticamente):")
    ancho = input("Ancho deseado: ").strip()
    alto = input("Alto deseado: ").strip()
    
    try:
        ancho = int(ancho) if ancho else None
        alto = int(alto) if alto else None
    except ValueError:
        print("Error: Las dimensiones deben ser números enteros")
        sys.exit(1)
    
    if ancho is None and alto is None:
        print("Error: Debe especificar al menos ancho o alto")
        sys.exit(1)
    
    # Obtener color de relleno
    usar_color_personalizado = input("\n¿Usar color personalizado para el relleno? (s/n): ").lower().strip()
    color_relleno = obtener_color_interactivo() if usar_color_personalizado == 's' else (0, 0, 0)
    
    # Obtener ruta de salida
    ruta_salida = input("\nRuta para guardar la imagen redimensionada: ").strip()
    if not ruta_salida:
        ruta_salida = "imagen_redimensionada.jpg"
        print(f"Usando nombre por defecto: {ruta_salida}")
    
    # Procesar la imagen
    redimensionar_con_relacion_aspecto(ruta_imagen, ruta_salida, ancho, alto, color_relleno)

if __name__ == "__main__":
    # Configurar parser de argumentos
    parser = argparse.ArgumentParser(
        description='Redimensiona imágenes manteniendo la relación de aspecto.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    parser.add_argument('-i', '--input', help='Ruta de la imagen de entrada')
    parser.add_argument('-o', '--output', help='Ruta de la imagen de salida')
    parser.add_argument('-w', '--width', type=int, help='Ancho deseado')
    parser.add_argument('-ht', '--height', type=int, help='Alto deseado')
    parser.add_argument('-c', '--color', nargs=3, type=int, 
                       metavar=('R', 'G', 'B'), help='Color RGB para el relleno (0-255)')
    
    # Si no hay argumentos, usar modo interactivo
    if len(sys.argv) == 1:
        modo_interactivo()
    else:
        args = parser.parse_args()
        
        if not args.input or not args.output:
            parser.error("Se requieren --input y --output en modo no interactivo")
        
        try:
            color_relleno = tuple(args.color) if args.color else (0, 0, 0)
            if args.color and any(c < 0 or c > 255 for c in args.color):
                raise ValueError("Los valores de color deben estar entre 0 y 255")
                
            redimensionar_con_relacion_aspecto(
                args.input, args.output, args.width, args.height, color_relleno)
        except ValueError as e:
            print(f"Error: {str(e)}", file=sys.stderr)
            sys.exit(1)