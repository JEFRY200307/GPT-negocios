# -*- mode: python ; coding: utf-8 -*-
"""
Configuración de PyInstaller para Osterwalder AI Engine v2.0.

Uso:
    pyinstaller build.spec

Modo: --onedir
El .exe es el punto de entrada; los recursos pesados se incluyen en la carpeta interna.
"""

import os
from PyInstaller.utils.hooks import collect_data_files, collect_submodules, copy_metadata

transformers_datas = collect_data_files("transformers", include_py_files=True)
transformers_datas += copy_metadata("transformers")

llama_cpp_datas = collect_data_files("llama_cpp")

block_cipher = None

a = Analysis(
    ["main.py"],
    pathex=["."],
    binaries=[],
    datas=[
        # Incluir la carpeta engine/ completa (modelos y vector_db)
        ("engine", "engine"),
        # Incluir estilos Qt
        ("src/presentation/styles", "src/presentation/styles"),
    ] + transformers_datas + llama_cpp_datas,
    hiddenimports=[
        "chromadb",
        "sentence_transformers",
        "PySide6.QtWidgets",
        "PySide6.QtCore",
        "PySide6.QtGui",
        "ollama",
    ] + collect_submodules("transformers"),
    hookspath=["build_hooks"],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        "tkinter",
        "matplotlib",
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
    module_collection_mode={
        "transformers": "py",
    },
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="GPT_Osterwalder",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,           # --windowed: sin consola visible
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    # icon="docs/assets/icon.ico",  # Descomentar cuando tengas el icono
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="GPT_Osterwalder",
)
