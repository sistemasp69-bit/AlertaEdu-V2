"""Récord académico: intentos fallidos de cada materia por semestre."""
import json
import unicodedata
from collections import Counter
from pydantic import BaseModel, Field, model_validator, field_validator

def subject_key(name):
    return ''.join(c for c in unicodedata.normalize('NFKD', ' '.join(name.split()).casefold()) if not unicodedata.combining(c))

class Attempt(BaseModel):
    semestre: int = Field(ge=1, le=15)
    materia: str = Field(min_length=1, max_length=150)
    intentos: int = Field(ge=0, le=3)
    @field_validator('materia')
    @classmethod
    def clean(cls, value):
        value = ' '.join(value.split())
        if not value or any(c in value for c in '|;') or value.startswith(('=', '+', '@')):
            raise ValueError('Nombre de materia inválido')
        return value

class AcademicRecord(BaseModel):
    semestre: int = Field(ge=1, le=15)
    record_academico: list[Attempt] = Field(default_factory=list, max_length=450)
    @model_validator(mode='after')
    def validate_record(self):
        seen=set()
        for entry in self.record_academico:
            key=(entry.semestre,subject_key(entry.materia))
            if entry.semestre > self.semestre:
                raise ValueError('No se permiten semestres posteriores al actual')
            if key in seen:
                raise ValueError('Materia repetida en el mismo semestre: indica el total de intentos en una sola fila')
            if entry.intentos == 0 and key[1] != 'sin reprobadas':
                raise ValueError('Para un semestre sin reprobaciones usa Sin reprobadas | 0')
            if key[1]=='sin reprobadas' and entry.intentos!=0:
                raise ValueError('Sin reprobadas debe llevar 0 intentos')
            seen.add(key)
        for sem in range(1,self.semestre+1):
            if (sem,'sin reprobadas') in seen and sum(k[0]==sem for k in seen)>1:
                raise ValueError('No mezcles Sin reprobadas con intentos fallidos en un semestre')
        return self

def parse_record(text):
    result=[]
    for line in str(text or '').replace(';','\n').splitlines():
        if not line.strip(): continue
        parts=[p.strip() for p in line.split('|')]
        if len(parts)!=3:
            raise ValueError('Récord: usa Semestre | Materia | Intentos fallidos; para un semestre limpio usa 1 | Sin reprobadas | 0')
        result.append({'semestre':int(parts[0]),'materia':parts[1],'intentos':int(parts[2])})
    return result

def assess(record):
    counts=Counter()
    names={}
    for e in record.record_academico:
        if e.intentos:
            key=subject_key(e.materia); counts[key]+=e.intentos; names.setdefault(key,e.materia)
    maximum=max(counts.values(), default=0)
    missing=sorted(set(range(1,record.semestre+1))-{e.semestre for e in record.record_academico})
    level='Alto' if maximum>=2 else 'Sin evaluar' if missing else 'Medio' if maximum==1 else 'Bajo'
    return {'nivel_orientativo':level,'puntos':min(maximum,3),'max_puntos':3,
            'max_intentos':maximum,'total_reprobaciones':sum(counts.values()),
            'perdida_semestre':maximum>=3,'semestres_pendientes':missing,
            'materias_criticas':[{'materia':names[k],'intentos':v} for k,v in sorted(counts.items())],
            'metodo':'Récord académico: intentos acumulados por materia, reglas NO IA'}

def decode_record(value):
    return json.loads(value) if value else []

def record_summary(row):
    data=dict(row)
    record=AcademicRecord(semestre=data['semestre'],record_academico=decode_record(data.get('record_academico')))
    result=assess(record)
    for k in ('promedio','asistencia','materias','riesgo_anterior'):
        data.pop(k,None)
    data.update(record_academico=record.model_dump()['record_academico'],**result)
    return data

def record_text(entries):
    return '; '.join(f"{e['semestre']} | {e['materia']} | {e['intentos']}" for e in entries)
