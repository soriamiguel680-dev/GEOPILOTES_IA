"""Arranque en Render Web Service (Start Command: python servidor_publico.py)."""
import os,sys,subprocess
port=os.getenv('PORT','8501')
cmd=[sys.executable,'-m','streamlit','run','app.py','--server.address=0.0.0.0',
     f'--server.port={port}','--server.headless=true','--browser.gatherUsageStats=false']
raise SystemExit(subprocess.call(cmd))
