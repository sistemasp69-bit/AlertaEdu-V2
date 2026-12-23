# AlertaEdu · Récord académico v2
- El sistema ya no utiliza asistencia ni promedio para la evaluación institucional. Los campos históricos se conservan únicamente para evitar pérdida de datos.
- Se permite el formato por asignatura: `Nivel | Código — Materia | Matrícula | Estado`. Estados: APROBADO, REPROBADO, CURSANDO. Registrar la matrícula más reciente de cada asignatura; el código identifica la materia.
- Si la matrícula N está aprobada o cursando, se contabilizan N-1 fallos históricos; si la matrícula N está reprobada, se contabilizan N fallos. No registrar una matrícula futura ni convertir una nota parcial en reprobación.
- El formato antiguo `Nivel | Materia | Intentos fallidos` sigue admitido, sin inferir estados. `Nivel | Sin reprobadas | 0` declara un nivel conocido sin fallos.
- 0 fallos: bajo; 1–2 fallos acumulados: medio si hay récord completo. Tres fallos en distintas materias: alto preventivo, decisión orientativa de diseño. Dos fallos de una asignatura pendiente: alto, última oportunidad. Reprobar la tercera matrícula de la misma asignatura: indicador de pérdida de carrera según el criterio solicitado. Aprobar la tercera matrícula no implica pérdida. El sistema no cancela matrículas ni realiza actos administrativos.
- Los datos incompletos no se marcan como bajo. Se conserva la base, las evaluaciones y seguimientos anteriores. El indicador anterior queda archivado. Las comparaciones de intervenciones no mezclan la escala anterior con la nueva.
- Pruebas locales: `python -m unittest discover -s tests -p test_record_academico.py -v`. Validar importación y perfiles en el despliegue.
- La plantilla Excel se descarga desde Estudiantes. No se importa directamente el PDF oficial; utilizar sus códigos, matrículas y estados para registrar el historial.
- La sección UCI sigue separada. El modelo institucional no está validado para estas variables; la clasificación es por reglas.
