import os
import urllib.request
import zipfile
import shutil

def setup_fonts():
    fonts_dir = "fonts"
    if not os.path.exists(fonts_dir):
        os.makedirs(fonts_dir)
        print("Created fonts/ directory.")
    
    regular_path = os.path.join(fonts_dir, "Inter-Regular.ttf")
    bold_path = os.path.join(fonts_dir, "Inter-Bold.ttf")
    
    if os.path.exists(regular_path) and os.path.exists(bold_path):
        print("Fonts already exist.")
        return
        
    zip_url = "https://fonts.google.com/download?family=Inter"
    zip_path = "inter.zip"
    
    try:
        print("Downloading Inter font zip...")
        urllib.request.urlretrieve(zip_url, zip_path)
        print("Download complete. Extracting...")
        
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            # The structure is variable, so we'll look for the files by name
            for file_info in zip_ref.infolist():
                filename = os.path.basename(file_info.filename)
                if filename in ["Inter-Regular.ttf", "Inter-Bold.ttf", "Inter[opsz,wght].ttf"]:
                    # In newer Google Fonts zips, variable fonts might just be Inter[opsz,wght].ttf or in a static folder.
                    # Let's extract to temp and see.
                    pass
            zip_ref.extractall("temp_fonts")
            
        # Search for regular and bold, they might be in static/ folder
        found_regular = False
        found_bold = False
        for root, dirs, files in os.walk("temp_fonts"):
            for file in files:
                if file == "Inter-Regular.ttf":
                    shutil.copy(os.path.join(root, file), regular_path)
                    found_regular = True
                elif file == "Inter-Bold.ttf":
                    shutil.copy(os.path.join(root, file), bold_path)
                    found_bold = True
                elif file.endswith(".ttf") and "opsz,wght" in file:
                    # If it's a variable font and we didn't find static, we could use it, but static is preferred for PIL
                    pass
                    
        if found_regular and found_bold:
            print("Successfully extracted Inter-Regular and Inter-Bold.")
        else:
            print(f"Failed to find exact static fonts. Found regular: {found_regular}, bold: {found_bold}")
            
    except Exception as e:
        print(f"Error downloading/extracting fonts: {e}")
    finally:
        if os.path.exists(zip_path):
            os.remove(zip_path)
        if os.path.exists("temp_fonts"):
            shutil.rmtree("temp_fonts")

if __name__ == "__main__":
    setup_fonts()
