import unittest
from pydantic import ValidationError
from app.record_academico import AcademicRecord, assess, parse_record, record_summary, record_text

def result(text, semester=1):
    return assess(AcademicRecord(semestre=semester,record_academico=parse_record(text)))

class RecordTest(unittest.TestCase):
    def test_legacy(self):
        for n,level,lost in [(0,'Bajo',False),(1,'Medio',False),(2,'Alto',False),(3,'Alto',True)]:
            with self.subTest(n=n):
                text='; '.join(f'{i} | '+('Cálculo | 1' if i<=n else 'Sin reprobadas | 0') for i in range(1,6))
                r=result(text,5)
                self.assertEqual((r['nivel_orientativo'],r['perdida_carrera']),(level,lost))
    def test_distinct(self):
        r=result('1 | Cálculo | 1; 1 | Física | 1; 1 | Álgebra | 1')
        self.assertEqual((r['nivel_orientativo'],r['materias_reprobadas_distintas'],r['perdida_carrera']),('Alto',3,False))
    def test_approved_first(self):
        self.assertEqual(result('1 | CAL101 — Cálculo | 1 | APROBADO')['nivel_orientativo'],'Bajo')
    def test_third_current(self):
        r=result('1 | CAL101 — Cálculo | 3 | CURSANDO')
        self.assertEqual((r['total_reprobaciones'],r['situacion'],r['perdida_carrera']),(2,'Última oportunidad de matrícula',False))
    def test_third_approved(self):
        r=result('1 | CAL101 — Cálculo | 3 | APROBADO')
        self.assertEqual((r['total_reprobaciones'],r['max_pendientes'],r['perdida_carrera']),(2,0,False))
    def test_third_failed(self):
        self.assertTrue(result('1 | CAL101 — Cálculo | 3 | REPROBADO')['perdida_carrera'])
    def test_normalized(self):
        self.assertTrue(result('1 | CÁLCULO | 2; 2 | calculo | 1',2)['perdida_carrera'])
    def test_unknown(self):
        self.assertEqual(result('',5)['nivel_orientativo'],'Sin evaluar')
        self.assertEqual(result('1 | Sin reprobadas | 0',5)['nivel_orientativo'],'Sin evaluar')
    def test_invalid(self):
        for value in ('1 | Cálculo | 1; 1 | calculo | 2','1 | Sin reprobadas | 0; 1 | Cálculo | 1','6 | Cálculo | 1','1 | Física | 4','1 | CAL — Cálculo | 4 | CURSANDO','1 | CAL — Cálculo | 1 | APROBADO; 2 | CAL — Otro | 2 | APROBADO'):
            with self.subTest(value=value),self.assertRaises(ValidationError):
                result(value,5)
    def test_legacy_no_grade_leak(self):
        row=record_summary({'semestre':5,'record_academico':None,'promedio':8,'asistencia':99,'materias':'[]','riesgo':'Sin evaluar'})
        self.assertNotIn('promedio',row)
        self.assertNotIn('asistencia',row)
        self.assertEqual(row['nivel_orientativo'],'Sin evaluar')
    def test_roundtrip(self):
        a=AcademicRecord(semestre=2,record_academico=parse_record('1 | CAL — Cálculo | 2 | APROBADO; 2 | RED — Redes | 3 | CURSANDO'))
        b=AcademicRecord(semestre=2,record_academico=parse_record(record_text(a.model_dump()['record_academico'])))
        self.assertEqual(a,b)
