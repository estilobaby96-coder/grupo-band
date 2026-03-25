from PIL import Image

def remove_black_background(input_path, output_path, tolerance=10):
    img = Image.open(input_path).convert("RGBA")
    data = img.getdata()
    new_data = []
    
    for item in data:
        # Check if the pixel is close to black
        if item[0] < tolerance and item[1] < tolerance and item[2] < tolerance:
            # Change to transparent
            new_data.append((0, 0, 0, 0))
        else:
            new_data.append(item)
            
    img.putdata(new_data)
    img.save(output_path, "PNG")
    print(f"Salvou imagem transparente em: {output_path}")

if __name__ == "__main__":
    import sys
    try:
        remove_black_background(r"C:\Users\bande\Desktop\Originals\LOGO ART FINAL.png", r"C:\Users\bande\Desktop\portalband\admin_system\logo.png")
    except Exception as e:
        print(f"Error: {e}")
