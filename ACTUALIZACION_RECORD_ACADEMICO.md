# Actualización: récord académico
- No modifica usuarios, cuentas, tutorías ni el laboratorio experimental UCI.
- Al arrancar se agregan columnas de historial; no se borran notas antiguas. Los registros sin historial pasan a Sin evaluar y conservan el riesgo anterior en riesgo_anterior.
- Entradas por estudiante: codigo,nombre,carrera,semestre,record_academico.
- Campo record_academico: `1 | Cálculo | 1; 2 | Cálculo | 1; 3 | Sin reprobadas | 0`. Separa entradas con punto y coma. Cada entrada contiene semestre, nombre/código estable de la materia y cantidad de intentos fallidos durante ese semestre. No marcar como limpio un semestre desconocido.
- Se suman reprobaciones de la misma materia en diferentes semestres (no se suman materias diferentes para determinar pérdida). Cero = Bajo, uno = Medio, dos = Alto, tres = Alto con indicador de pérdida del semestre según el criterio solicitado. Es una regla operativa, no un modelo de ML ni resolución administrativa oficial. Si faltan semestres no se afirma riesgo bajo o medio, pero dos intentos o más ya justifican alerta.
- El modelo institucional anterior no sirve para las nuevas variables; el laboratorio UCI queda separado.
- Antes de desplegar: respaldo de Supabase; pausar tarea programada en Windows hasta reemplazar su CSV/Excel por el formato nuevo. El importador rechaza las plantillas antiguas sin record_academico.
- Pruebas: python -m pytest -q tests/test_record_academico.py. Validar en un entorno apartado: crear/editar un expediente, importar CSV/XLSX, filtrar y exportar, consultar alerta, portal estudiante/docente y cuenta administrador.
