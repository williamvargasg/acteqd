@echo off
echo ========================================
echo   ACTIVANDO ENTORNO VIRTUAL
echo ========================================
echo.
echo Activando entorno virtual...
call venv\Scripts\activate.bat
echo.
echo ✅ Entorno virtual activado!
echo.
echo Comandos disponibles:
echo   python main.py --interactive    (Modo interactivo)
echo   python main.py --help          (Ver todas las opciones)
echo   python ejemplo_uso.py          (Ejecutar ejemplos)
echo.
echo Para desactivar: deactivate
echo ========================================
echo.
echo Presiona cualquier tecla para abrir una nueva ventana de comandos...
pause >nul
start cmd /k "venv\Scripts\activate.bat"