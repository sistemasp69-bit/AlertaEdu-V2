# PROBAR RECUPERACION COMPLETA EN ALERTAEDU

## Lo confirmado
- El proyecto Supabase `postgresql://postgres.opdccejmaeknjegzljem:[YOUR-DATABASE-PASSWORD]@aws-1-ca-central-1.pooler.supabase.com:5432/postgres` esta activo. Existen 13 tablas protegidas.
- Al revisar el proyecto el 18/11/2026 habia **0 usuarios y 0 correos verificados**. Por tanto todavia no hay una cuenta que pueda solicitar recuperacion real.
- Las pruebas automatizadas simulan envio de correo. No confirman entrega real a Gmail.

## Lo que falta obligatoriamente (sin poner claves en ChatGPT)
1. Publicar el proyecto FastAPI en el servicio de alojamiento que elijas. En Render se requiere un repositorio Git y elegir el espacio de trabajo autorizado. No hay un despliegue verificado en este paquete.
2. En Render > Environment poner `DATABASE_URL` (Supabase, cadena **Session pooler** recomendada para IPv4), `ALERTAEDU_ENV=production`, `ALERTAEDU_BOOTSTRAP_TOKEN` aleatorio de 24+ caracteres, `ALERTAEDU_EMAIL_PROVIDER=resend`, `RESEND_API_KEY`, `RESEND_FROM_EMAIL` de un dominio verificado. Nunca incluir esas claves en el ZIP o GitHub.
3. Para usar **Gmail SMTP desde Windows** en lugar de Resend, poner en `.env` `ALERTAEDU_EMAIL_PROVIDER=gmail`, `ALERTAEDU_SMTP_USER` y `ALERTAEDU_SMTP_APP_PASSWORD` (contraseña de aplicacion). Gmail SMTP no es apto para Render Free por el bloqueo de puertos.
4. Crear la primera cuenta de administrador desde `/setup` usando la clave privada configurada en Render. Registrar y verificar un Gmail desde la seccion de cuenta.
5. Para comprobar SOLO el envio real, ejecutar `PROBAR_CORREO_WINDOWS.bat`.
6. Para comprobar el flujo REAL completo de registro/verificacion, solicitud, cambio e invalidacion, ejecutar `PROBAR_RECUPERACION_COMPLETA_WINDOWS.bat`. Primero elige opcion 1 (diagnostico sin cambios). Opcion 2 cambia realmente la clave: usa una **cuenta de pruebas**.

## Criterios de exito
- La prueba de envio es aceptada por Gmail SMTP/Resend y el correo llega a Recibidos o Spam.
- El enlace recibido es valido y permite cambiar la contrasena dentro de 15 minutos.
- La contrasena anterior ya no permite iniciar sesion.
- El enlace usado no se puede reutilizar.

**Aviso:** Sin las credenciales de un proveedor de correo no es posible enviar un Gmail real. El hecho de tener Supabase y Render conectados a ChatGPT no crea automaticamente esas credenciales.

**Windows:** primero ejecuta `INICIAR_WINDOWS.bat` para instalar las dependencias en `.venv`; luego `PROBAR_RECUPERACION_COMPLETA_WINDOWS.bat` para usar ese mismo Python.
