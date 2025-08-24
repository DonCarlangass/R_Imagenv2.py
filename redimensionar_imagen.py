from PIL import Image, ImageOps
import argparse

def resize_with_aspect_ratio(image_path, output_path, target_width=None, target_height=None, fill_color=(0, 0, 0)):
    """
    Redimensiona una imagen manteniendo la relación de aspecto, añadiendo barras negras si es necesario.
    
    Args:
        image_path (str): Ruta de la imagen de entrada.
        output_path (str): Ruta donde guardar la imagen resultante.
        target_width (int): Ancho deseado. Si es None, se calcula en base al alto.
        target_height (int): Alto deseado. Si es None, se calcula en base al ancho.
        fill_color (tuple): Color RGB para las barras (negro por defecto).
    """
    # Abrir la imagen original
    original_image = Image.open(image_path)
    original_width, original_height = original_image.size
    original_ratio = original_width / original_height
    
    # Determinar las dimensiones objetivo
    if target_width is not None and target_height is not None:
        # Ambos valores proporcionados, usarlos directamente
        pass
    elif target_width is not None:
        # Calcular altura manteniendo relación de aspecto
        target_height = int(target_width / original_ratio)
    elif target_height is not None:
        # Calcular ancho manteniendo relación de aspecto
        target_width = int(target_height * original_ratio)
    else:
        raise ValueError("Debes proporcionar al menos target_width o target_height")
    
    # Redimensionar la imagen manteniendo la relación de aspecto
    if original_width / original_height > target_width / target_height:
        # La imagen es más ancha que el objetivo, añadir barras arriba y abajo
        new_width = target_width
        new_height = int(target_width / original_ratio)
        resized_image = original_image.resize((new_width, new_height), Image.LANCZOS)
        
        # Calcular el padding necesario
        padding_top = (target_height - new_height) // 2
        padding_bottom = target_height - new_height - padding_top
        padding = (0, padding_top, 0, padding_bottom)  # izquierda, arriba, derecha, abajo
        
        # Añadir barras negras
        final_image = ImageOps.expand(resized_image, padding, fill=fill_color)
    else:
        # La imagen es más alta que el objetivo, añadir barras a los lados
        new_height = target_height
        new_width = int(target_height * original_ratio)
        resized_image = original_image.resize((new_width, new_height), Image.LANCZOS)
        
        # Calcular el padding necesario
        padding_left = (target_width - new_width) // 2
        padding_right = target_width - new_width - padding_left
        padding = (padding_left, 0, padding_right, 0)  # izquierda, arriba, derecha, abajo
        
        # Añadir barras negras
        final_image = ImageOps.expand(resized_image, padding, fill=fill_color)
    
    # Guardar la imagen resultante
    final_image.save(output_path)
    print(f"Imagen guardada en {output_path} con dimensiones {target_width}x{target_height}")

if __name__ == "__main__":
    # Configurar el parser de argumentos
    parser = argparse.ArgumentParser(description='Redimensiona una imagen manteniendo la relación de aspecto con barras negras.')
    parser.add_argument('input', help='Ruta de la imagen de entrada')
    parser.add_argument('output', help='Ruta de la imagen de salida')
    parser.add_argument('--width', type=int, help='Ancho deseado de la imagen de salida')
    parser.add_argument('--height', type=int, help='Alto deseado de la imagen de salida')
    parser.add_argument('--color', nargs=3, type=int, metavar=('R', 'G', 'B'), 
                        help='Color RGB para las barras (0-255) (por defecto: negro)')
    
    args = parser.parse_args()
    
    # Validar argumentos
    if args.width is None and args.height is None:
        parser.error("Debes proporcionar al menos --width o --height")
    
    fill_color = (0, 0, 0)  # Negro por defecto
    if args.color:
        fill_color = tuple(args.color)
    
    # Llamar a la función principal
    resize_with_aspect_ratio(args.input, args.output, args.width, args.height, fill_color)