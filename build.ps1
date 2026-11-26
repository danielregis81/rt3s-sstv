# Builds a single-file Windows executable (needs: pip install pyserial pyinstaller)
python -m PyInstaller --noconsole --onefile --name RT3S-SSTV --hidden-import serial.tools.list_ports RT3S_SSTV.pyw
Write-Host "Done: dist\RT3S-SSTV.exe"
