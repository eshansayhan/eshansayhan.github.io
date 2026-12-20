@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo === TXT ve Resim Senkronizasyonu ===
python scripts\build_from_txt.py
python scripts\validate_site.py
echo.
pause
