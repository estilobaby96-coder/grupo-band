from rembg import remove
from PIL import Image
import traceback

try:
    input_path = r"C:\Users\bande\Desktop\Originals\LOGO ART FINAL.png"
    output_path = r"C:\Users\bande\Desktop\portalband\admin_system\logo.png"

    input_image = Image.open(input_path)
    # Remove the background
    output_image = remove(input_image)
    # Save as PNG to support transparency
    output_image.save(output_path, "PNG")
    print("Logo official processed and saved successfully.")
except Exception as e:
    print(f"Failed to remove bg: {e}")
    traceback.print_exc()
