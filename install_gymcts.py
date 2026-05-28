import urllib.request
import zipfile
import io
import os

url = "https://github.com/nasuta/gymcts/archive/refs/heads/main.zip"
print(f"Downloading {url}...")
try:
    with urllib.request.urlopen(url) as response:
        with zipfile.ZipFile(io.BytesIO(response.read())) as zip_ref:
            zip_ref.extractall(".")
    os.rename("gymcts-main/gymcts", "src/gymcts")
    print("gymcts installed in src/gymcts")
except Exception as e:
    print(f"Error: {e}")
