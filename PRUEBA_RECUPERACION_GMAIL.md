# Probar recuperación de AlertaEdu y llegada a Gmail

## Paso A: comprobar un correo REAL (sin poner las claves en ChatGPT)

1. En Windows, descomprime el ZIP y haz doble clic en `PROBAR_CORREO_WINDOWS.bat`.
2. Elige `1` para Gmail SMTP desde tu PC o `2` para Resend HTTPS desde cualquier PC. Render Free bloquea Gmail SMTP en los puertos 25, 465 y 587; para usar Render Free elige Resend.
3. Introduce **en tu propia computadora** el remitente, el Gmail de destino y la contraseña de aplicación de Google o API key de Resend. No se guarda ninguna clave en archivos.
4. Busca el asunto `AlertaEdu - prueba de entrega` en Recibidos y Spam.

> Para Gmail SMTP se necesita verificación en dos pasos y una contraseña de aplicación cuando Google permita generar una. En Render Free se recomienda el proveedor `resend` con `RESEND_API_KEY`, `RESEND_FROM_EMAIL` y `ALERTAEDU_EMAIL_PROVIDER=resend`.

## Paso B: comprobar el flujo COMPLETO de recuperación (requiere AlertaEdu corriendo y conectado a Supabase)

1. Configura `DATABASE_URL` de Supabase dentro de tu propio `.env` (no lo publiques).
2. Configura `ALERTAEDU_EMAIL_PROVIDER=gmail` y `ALERTAEDU_SMTP_USER`/`ALERTAEDU_SMTP_APP_PASSWORD` para pruebas **locales**; o las variables de Resend para Render.
3. Inicia AlertaEdu en Windows con `INICIAR_WINDOWS.bat`; abre `http://127.0.0.1:8000`.
4. Inicia sesión como usuario de prueba y, desde **Mi cuenta**, registra un Gmail; abre el enlace recibido o copia el código para verificarlo.
5. Cierra sesión y abre `/login`. Pulsa **¿Olvidaste tu contraseña? Recuperar por Gmail**. Introduce el Gmail verificado.
6. Revisa el Gmail, abre el enlace y cambia por una contraseña nueva de al menos 12 caracteres.
7. Comprueba que puedes iniciar sesión con la contraseña nueva y que la anterior deja de funcionar. El enlace debe ser de un solo uso y vencer en 15 minutos.

**La prueba A verifica solo el transporte real del correo. La prueba B comprueba la integración completa entre interfaz, backend, base Supabase y envío.** No uses contraseñas reales de personas para las pruebas y no copies tokens a terceros.

Si un email no llega: verifica Spam, el error mostrado en la consola, los registros de Resend y las variables de entorno. El endpoint de recuperación devuelve siempre una respuesta genérica por privacidad, incluso si el correo no existe o no pudo enviarse.
