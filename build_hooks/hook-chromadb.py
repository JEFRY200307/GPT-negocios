"""
Hook personalizado para chromadb — asegura que las migraciones
y archivos de schema se incluyan correctamente en el .exe.
"""
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

datas = collect_data_files("chromadb", includes=["**/*.json", "**/*.sql", "**/*.py"])
hiddenimports = collect_submodules("chromadb")
