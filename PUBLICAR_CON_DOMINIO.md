# AlertaEdu — publicación gratuita en Render y Supabase

## Qué servicio hace cada cosa
- **GitHub:** guarda el código; GitHub Pages solo publica sitios estáticos y no ejecuta FastAPI.
- **Render:** ejecuta FastAPI y asigna una URL HTTPS gratuita `*.onrender.com`.
- **Supabase:** aloja PostgreSQL.
- **Google Apps Script:** manda los correos desde tu Gmail por HTTPS. Así no dependes de SMTP ni compras un dominio propio.

Render puede pausar el servicio gratuito cuando está inactivo. Al abrir un enlace después de una pausa, espera a que el servicio vuelva a arrancar.

## Configurar Gmail (una vez)
1. Entra en https://script.google.com/ con el Gmail remitente y crea un proyecto.
2. Copia el contenido de `integrations/google_apps_script/Code.gs` en `Code.gs` y guarda.
3. Genera un token local largo, sin compartirlo:
   ```powershell
   python -c "import secrets; print(secrets.token_urlsafe(40))"
   ```
4. En Apps Script, abre **Project Settings > Script properties** y agrega la propiedad `ALERTAEDU_MAIL_TOKEN` con el token generado.
5. Ve a **Deploy > New deployment > Web app**. Configura **Execute as: Me** y el acceso como **Anyone**; autoriza el envío de correo cuando Google lo solicite.
6. Copia la URL del despliegue que termina en `/exec`. No uses la URL `/dev`.

La cuenta personal de Gmail tiene una cuota publicada de 100 destinatarios al día para Apps Script; Google puede cambiar sus cuotas. Revisa **Executions** en Apps Script si un envío falla.

## Subir el código a GitHub y desplegarlo en Render
1. Crea un repositorio GitHub, preferiblemente privado, y sube el contenido de esta carpeta. `render.yaml` debe quedar en la raíz. No subas `.env`, contraseñas ni tokens.
2. En https://dashboard.render.com/ elige **New > Blueprint**, conecta GitHub y selecciona el repositorio. Usa el plan **Free**.
3. En las variables de entorno de Render configura:
   - `DATABASE_URL`: URL de Supabase **Session pooler**, con la contraseña real y `sslmode=require`. No la compartas.
   - `ALERTAEDU_BOOTSTRAP_TOKEN`: cadena aleatoria larga que solo tú conozcas.
   - `GOOGLE_APPS_SCRIPT_URL`: URL `/exec` de Apps Script.
   - `GOOGLE_APPS_SCRIPT_TOKEN`: el mismo token que guardaste en `ALERTAEDU_MAIL_TOKEN` en Apps Script.
   - `ALERTAEDU_EMAIL_PROVIDER=apps_script`, `ALERTAEDU_ENV=production` y `ALERTAEDU_SEED_DEMO=0` ya vienen declaradas en `render.yaml`.
   - Deja `ALERTAEDU_BASE_URL` sin definir; Render usará `RENDER_EXTERNAL_URL` para formar los enlaces. Solo cambia eso si conectas un dominio web propio.
4. Espera el despliegue y abre la URL HTTPS `*.onrender.com` que muestra Render. Crea la cuenta administradora con `ALERTAEDU_BOOTSTRAP_TOKEN`.
5. Inicia sesión, registra y verifica tu Gmail en **Mi cuenta**. Luego cierra sesión, pulsa **¿Olvidaste tu contraseña?** y prueba el enlace que llegue al correo. El enlace debe abrir el mismo servicio de Render.

GitHub no puede ser el servidor de esta aplicación FastAPI. Usa GitHub para el código y Render para el backend; no necesitas comprar un dominio para probarla.

## Si ya tienes un dominio web
En Render abre **Settings > Custom Domains** y sigue los registros DNS que Render indique. Después configura `ALERTAEDU_BASE_URL` en Render como `https://tu-dominio`, sin rutas, parámetros ni barra final. El dominio del sitio puede ser distinto al Gmail remitente.

## Seguridad y comprobación
- Nunca publiques `.env`, `DATABASE_URL`, `ALERTAEDU_BOOTSTRAP_TOKEN` ni `GOOGLE_APPS_SCRIPT_TOKEN`.
- No pongas contraseñas de Supabase ni claves de servicio en el navegador o en GitHub.
- Ejecuta `python -m unittest discover -s tests -v` para validar el flujo con el envío simulado.
- Cuando Render muestre la URL, ejecuta `python VERIFICAR_PUBLICACION.py https://tu-servicio.onrender.com`.
- La comprobación remota de salud no envía correo. La entrega real solo se confirma después de configurar Apps Script y hacer una prueba desde la aplicación.
- Antes de usar datos reales de estudiantes, revisa permisos, privacidad y seguridad del proyecto.

## Estado
El código puede desplegarse, pero la publicación requiere acceso a tus cuentas GitHub, Render, Supabase y Gmail. Configura allí las variables secretas; no las envíes por este chat.
