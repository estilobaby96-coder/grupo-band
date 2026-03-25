import zipfile
import shutil
import os

dest_file = r"C:\Users\bande\Desktop\portalband\templates\contrato_base.docx"

temp_dir = "temp_docx_extract2"
os.makedirs(temp_dir, exist_ok=True)

with zipfile.ZipFile(dest_file, 'r') as zip_ref:
    zip_ref.extractall(temp_dir)

doc_xml = os.path.join(temp_dir, "word", "document.xml")
with open(doc_xml, 'r', encoding='utf-8') as f:
    content = f.read()

# Replace the specific hardcoded "Rua: " prefix with nothing to avoid double prefix.
# Wait, let's just make it say "em: " or just remove "Rua: ".
# "Residente e domiciliado na Rua:" is likely in the text.
# Let's replace "na Rua: {{ comprador_logradouro }}" or "na Rua:  {{ comprador_logradouro }}"
# The XML might have "na Rua: <some tags>{{ comprador_logradouro }}"
# Let's just simply replace "Rua: " with "" inside the XML, but ONLY if it's before the address.
# Actually, the simplest fix is to replace "na Rua: " with "na " OR "no endereço: "
# It's safer to just remove the prefix from python inside the string:
# If logradouro exactly starts with "RUA ", we chop it off! If it starts with "AVENIDA ", we chop it off! No wait, if we chop it off, it says "Rua: BRASIL" for an avenue, which the user might prefer over "Rua: AVENIDA BRASIL".

# Let's just remove "Rua: " from the template to make it universal
content = content.replace("na Rua:", "em:")

with open(doc_xml, 'w', encoding='utf-8') as f:
    f.write(content)

with zipfile.ZipFile(dest_file, 'w', zipfile.ZIP_DEFLATED) as zipf:
    for root, dirs, files in os.walk(temp_dir):
        for file in files:
            file_path = os.path.join(root, file)
            arcname = os.path.relpath(file_path, temp_dir)
            zipf.write(file_path, arcname)

shutil.rmtree(temp_dir)
print("Template updated to say 'em: ' instead of 'na Rua: '")
