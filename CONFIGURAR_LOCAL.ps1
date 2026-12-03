# Configura credenciales UNICAMENTE en la computadora del usuario.
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$projectRef = 'opdccejmaeknjegzljem'
$projectUrl = 'https://postgresql://postgres.opdccejmaeknjegzljem:[YOUR-DATABASE-PASSWORD]@aws-1-ca-central-1.pooler.supabase.com:5432/postgres.supabase.co'
$publishableKey = 'sb_publishable_U99FUDedGvJy37Uyiww6QA_lh3l1uDr'
Write-Host ''
Write-Host 'AlertaEdu - Configurar Supabase y Gmail' -ForegroundColor Cyan
Write-Host 'Tu clave queda guardada SOLO en este PC, en el archivo .env (no subir a GitHub).'
Write-Host 'ObtÃ©n la contraseÃ±a en Supabase > Project Settings > Database; si no la recuerdas, restablÃ©cela ahÃ­.'
Write-Host 'El endpoint directo puede requerir IPv6; si no funciona, usa el Session pooler de Connect.'
$session = Read-Host 'Pega la cadena Session pooler (opcional, Enter para usar tu conexiÃ³n directa)'
if ([string]::IsNullOrWhiteSpace($session)) {
    $hostUrl = 'db.postgresql://postgres.opdccejmaeknjegzljem:[YOUR-DATABASE-PASSWORD]@aws-1-ca-central-1.pooler.supabase.com:5432/postgres.supabase.co'
    $dbUser = 'postgres'
    $dbName = 'postgres'
    $dbPort = 5432
} else {
    # Session pooler URL, validada localmente. Debe ser de tu proyecto.
    try { $uri = [uri]$session } catch { throw 'La URL de Session pooler es invÃ¡lida.' }
    if ($uri.Scheme -ne 'postgresql' -and $uri.Scheme -ne 'postgres') { throw 'La cadena debe comenzar por postgresql:// o postgres://' }
    if ($uri.Host -notlike '*.pooler.supabase.com') { throw 'La URL de pooler no es de Supabase. CÃ³piala desde el panel Connect.' }
    $info = $uri.UserInfo.Split(':')[0]
    if ($info -ne ('postgres.' + $projectRef)) { throw 'La URL de pooler pertenece a otro proyecto.' }
    $hostUrl = $uri.Host
    $dbUser = $info
    $dbName = $uri.AbsolutePath.TrimStart('/')
    if (-not $dbName) { $dbName = 'postgres' }
    $dbPort = if ($uri.Port -gt 0) { $uri.Port } else { 5432 }
}
$secret = Read-Host 'ContraseÃ±a PostgreSQL (se oculta al escribir)' -AsSecureString
$bstr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secret)
try { $dbPassword = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($bstr) }
finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr) }
if ([string]::IsNullOrWhiteSpace($dbPassword)) { throw 'La contraseÃ±a no puede quedar vacÃ­a.' }
$encodedPassword = [Uri]::EscapeDataString($dbPassword)
$dbUrl = 'postgresql://' + $dbUser + ':' + $encodedPassword + '@' + $hostUrl + ':' + $dbPort + '/' + $dbName + '?sslmode=require'
# Gmail opcional; NO es la contraseÃ±a normal de tu cuenta.
$gmail = (Read-Host 'Cuenta Gmail remitente (opcional; Enter para configurar despuÃ©s)').Trim()
$gmailPassword = ''
if ($gmail) {
    $gmailSecret = Read-Host 'ContraseÃ±a de aplicaciÃ³n de Gmail (se oculta)' -AsSecureString
    $bstr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($gmailSecret)
    try { $gmailPassword = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($bstr) }
    finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr) }
    $gmailPassword = $gmailPassword.Replace(' ','')
}
$lines = @(
    'SUPABASE_URL=' + $projectUrl,
    'SUPABASE_PUBLISHABLE_KEY=' + $publishableKey,
    'DATABASE_URL=' + $dbUrl,
    'ALERTAEDU_BASE_URL=http://127.0.0.1:8000',
    'ALERTAEDU_SMTP_USER=' + $gmail,
    'ALERTAEDU_SMTP_APP_PASSWORD=' + $gmailPassword,
    'ALERTAEDU_SEED_DEMO=0'
)
$envPath = Join-Path $PSScriptRoot '.env'
[System.IO.File]::WriteAllText($envPath, ($lines -join "`n") + "`n", (New-Object System.Text.UTF8Encoding($false)))
Write-Host ''
Write-Host 'Archivo .env configurado en tu PC. NO lo compartas.' -ForegroundColor Green
Write-Host 'Ejecuta INICIAR_WINDOWS.bat para iniciar AlertaEdu.'



