@echo off
echo.
echo ==========================================================
echo         Osterwalder AI Engine - Build de Produccion       
echo ==========================================================
echo.

REM --- Verificar entorno virtual ---
if not exist ".venv\Scripts\python.exe" (
    echo [ERROR] No se encontro el entorno virtual .venv
    echo         Ejecuta: python -m venv .venv
    pause & exit /b 1
)

REM --- Activar entorno virtual ---
call .venv\Scripts\activate.bat
echo [OK] Entorno virtual activado

REM --- Instalar PyInstaller si no esta ---
python -c "import PyInstaller" 2>nul
if errorlevel 1 (
    echo [INFO] Instalando PyInstaller...
    pip install pyinstaller==6.10.0
)
echo [OK] PyInstaller disponible

REM --- Instalar pyinstaller-hooks-contrib ---
pip install pyinstaller-hooks-contrib -q
echo [OK] Hooks de PyInstaller actualizados

REM --- Pre-descargar el modelo de embeddings al proyecto ---
echo.
echo [INFO] Descargando modelo de embeddings (all-MiniLM-L6-v2)...
echo       Esto garantiza que el .exe no necesite internet para los embeddings.
python scripts\download_models.py
if errorlevel 1 (
    echo [WARN] No se pudo pre-descargar el modelo. Continuando...
)

REM --- Limpiar builds anteriores ---
echo.
echo [INFO] Limpiando builds anteriores...
if exist "dist\GPT_Osterwalder" rmdir /s /q "dist\GPT_Osterwalder"
if exist "build" rmdir /s /q "build"
echo [OK] Limpieza completada

REM --- Ejecutar PyInstaller ---
echo.
echo [INFO] Compilando el ejecutable (esto puede tardar 3-8 minutos)...
echo.
pyinstaller build.spec --noconfirm --clean

if errorlevel 1 (
    echo.
    echo [ERROR] El build fallo. Revisa los mensajes de error arriba.
    pause & exit /b 1
)

REM --- Verificar resultado ---
if not exist "dist\GPT_Osterwalder\GPT_Osterwalder.exe" (
    echo [ERROR] No se genero el ejecutable.
    pause & exit /b 1
)

REM --- Copiar archivos extra necesarios ---
echo.
echo [INFO] Copiando archivos de soporte...
if exist "knowledge" xcopy /e /i /y "knowledge" "dist\GPT_Osterwalder\knowledge" > nul
if exist ".env.example" copy /y ".env.example" "dist\GPT_Osterwalder\.env.example" > nul
copy /y "INSTALACION.txt" "dist\GPT_Osterwalder\LEEME.txt" > nul 2>&1

REM --- Resultado final ---
echo.
echo ==========================================================
echo   [OK]  BUILD COMPLETADO EXITOSAMENTE                     
echo ----------------------------------------------------------
echo   Ejecutable: dist\GPT_Osterwalder\GPT_Osterwalder.exe    
echo   Carpeta completa: dist\GPT_Osterwalder\                 
echo ==========================================================
echo.
pause
