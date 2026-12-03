"""DiagnÃ³stico seguro (no imprime la contraseÃ±a). Ejecutar con Python del entorno."""
from pathlib import Path
from dotenv import load_dotenv
import os, sys

load_dotenv(Path(__file__).resolve().parent / '.env')
project='opdccejmaeknjegzljem'
if os.getenv('SUPABASE_URL','').rstrip('/') != f'https://{project}.supabase.co':
    sys.exit('ERROR: SUPABASE_URL no coincide con el proyecto AlertaEdu.')
if not os.getenv('SUPABASE_PUBLISHABLE_KEY','').startswith('sb_publishable_'):
    sys.exit('ERROR: Falta SUPABASE_PUBLISHABLE_KEY.')
url=os.getenv('DATABASE_URL','').strip()
if not url or 'YOUR_DATABASE_PASSWORD' in url or '[YOUR-' in url:
    sys.exit('PENDIENTE: falta contraseÃ±a de PostgreSQL. Ejecuta CONFIGURAR_WINDOWS.bat en tu PC.')
from urllib.parse import urlsplit
parts=urlsplit(url)
if parts.hostname != f'db.{project}.supabase.co' and not (parts.hostname or '').endswith('.pooler.supabase.com'):
    sys.exit('ERROR: el host de DATABASE_URL no corresponde a Supabase.')
try:
    import psycopg
    with psycopg.connect(url, sslmode='require', connect_timeout=10, prepare_threshold=None) as c:
        with c.cursor() as cur:
            cur.execute('SELECT current_database(), current_user')
            db,user=cur.fetchone()
            cur.execute('SELECT count(*) FROM public.risk_settings')
            num=cur.fetchone()[0]
    print(f'OK: PostgreSQL conectado. Base: {db}. Usuario: {user}. Configuraciones de riesgo: {num}.')
except Exception as exc:
    print('NO SE PUDO CONECTAR: ' + type(exc).__name__)
    print('Comprueba la contraseÃ±a y usa Connect > Session pooler si tu red no admite IPv6.')
    sys.exit(1)



