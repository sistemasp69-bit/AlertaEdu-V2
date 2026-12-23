import pytest
from pydantic import ValidationError
from app.record_academico import AcademicRecord, assess, parse_record, record_summary

def result(text, semester=5):
    return assess(AcademicRecord(semestre=semester,record_academico=parse_record(text)))

@pytest.mark.parametrize('count,level,lost', [(0,'Bajo',False),(1,'Medio',False),(2,'Alto',False),(3,'Alto',True)])
def test_tries(count,level,lost):
    text='; '.join(f'{i} | '+('Cálculo | 1' if i<=count else 'Sin reprobadas | 0') for i in range(1,6))
    r=result(text)
    assert r['nivel_orientativo']==level and r['perdida_semestre']==lost

def test_three_different_subjects_are_not_loss():
    r=result('1 | Cálculo | 1; 1 | Física | 1; 1 | Álgebra | 1',1)
    assert r['max_intentos']==1 and not r['perdida_semestre']

def test_same_subject_normalized():
    r=result('1 | CÁLCULO | 2; 2 | calculo | 1',2)
    assert r['perdida_semestre']

def test_unknown():
    assert result('')['nivel_orientativo']=='Sin evaluar'
    assert result('1 | Sin reprobadas | 0')['nivel_orientativo']=='Sin evaluar'

@pytest.mark.parametrize('value',['1 | Cálculo | 1; 1 | calculo | 2','1 | Sin reprobadas | 0; 1 | Cálculo | 1','6 | Cálculo | 1','1 | Física | 4'])
def test_invalid(value):
    with pytest.raises(ValidationError): result(value)

def test_legacy_no_grade_leak():
    row=record_summary({'semestre':5,'record_academico':None,'promedio':8,'asistencia':99,'materias':'[]','riesgo':'Sin evaluar'})
    assert 'promedio' not in row and 'asistencia' not in row
    assert row['nivel_orientativo']=='Sin evaluar'
