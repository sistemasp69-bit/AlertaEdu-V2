"""Riesgo académico a partir del historial acumulado; sin notas ni asistencia."""
import json
import unicodedata
from collections import Counter
from typing import Literal
from pydantic import BaseModel, Field, model_validator, field_validator

def subject_key(name):
    # El código estable prevalece sobre el nombre cuando se registra código — nombre.
    name=name.split(' — ',1)[0]
    return ''.join(c for c in unicodedata.normalize('NFKD',' '.join(name.split()).casefold()) if not unicodedata.combining(c))

class Attempt(BaseModel):
    semestre: int = Field(ge=1,le=15)
    materia: str = Field(min_length=1,max_length=150)
    intentos: int = Field(default=0,ge=0,le=3)
    matricula: int | None = Field(default=None,ge=1,le=3)
    estado: Literal['APROBADO','REPROBADO','CURSANDO'] | None = None
    @field_validator('materia')
    @classmethod
    def clean(cls,value):
        value=' '.join(value.split())
        if not value or any(c in value for c in '|;') or value.startswith(('=','+','@')):
            raise ValueError('Nombre de materia inválido')
        return value
    @model_validator(mode='after')
    def validate_attempt(self):
        if (self.matricula is None)!=(self.estado is None):
            raise ValueError('Indica matrícula y estado juntos')
        if self.estado:
            if subject_key(self.materia)=='sin reprobadas':
                raise ValueError('Registra una asignatura real')
            self.intentos=self.matricula if self.estado=='REPROBADO' else self.matricula-1
        elif (self.intentos==0)!=(subject_key(self.materia)=='sin reprobadas'):
            raise ValueError('Usa Sin reprobadas | 0 para un nivel sin fallos o registra matrícula y estado')
        return self

class AcademicRecord(BaseModel):
    semestre:int=Field(ge=1,le=15)
    record_academico:list[Attempt]=Field(default_factory=list,max_length=450)
    @model_validator(mode='after')
    def validate_record(self):
        seen=set(); modes={}
        for e in self.record_academico:
            key=subject_key(e.materia)
            pair=(e.semestre,key)
            if e.semestre>self.semestre: raise ValueError('Nivel posterior al actual')
            if pair in seen: raise ValueError('Materia repetida en el mismo nivel')
            seen.add(pair)
            if key=='sin reprobadas': continue
            if key in modes and (modes[key] or e.estado):
                raise ValueError('Para matrícula y estado registra solo el resultado más reciente de cada código; no mezcles formatos')
            modes[key]=e.estado
        for sem in range(1,self.semestre+1):
            if (sem,'sin reprobadas') in seen and sum(k[0]==sem for k in seen)>1:
                raise ValueError('No mezcles Sin reprobadas con asignaturas del mismo nivel')
        return self

def parse_record(text):
    rows=[]
    for line in str(text or '').replace(';','\n').splitlines():
        if not line.strip(): continue
        a=[p.strip() for p in line.split('|')]
        if len(a)==3: rows.append({'semestre':int(a[0]),'materia':a[1],'intentos':int(a[2])})
        elif len(a)==4: rows.append({'semestre':int(a[0]),'materia':a[1],'matricula':int(a[2]),'estado':a[3].upper()})
        else: raise ValueError('Usa Nivel | Código — Materia | Matrícula | Estado; o Nivel | Sin reprobadas | 0')
    return rows

def assess(record):
    counts=Counter(); open_counts=Counter(); names={}; states={}
    for e in record.record_academico:
        if subject_key(e.materia)=='sin reprobadas': continue
        k=subject_key(e.materia); names.setdefault(k,e.materia)
        counts[k]+=e.intentos
        if e.estado!='APROBADO': open_counts[k]+=e.intentos
        states[k]=e.estado or 'HISTÓRICO'
    maximum=max(counts.values(),default=0)
    active_max=max(open_counts.values(),default=0)
    total=sum(counts.values())
    distinct=sum(n>0 for n in counts.values())
    missing=sorted(set(range(1,record.semestre+1))-{e.semestre for e in record.record_academico})
    lost=active_max>=3
    critical=active_max>=2
    # La tercera oportunidad es crítica. Tres fallos de materias distintas
    # son una alerta histórica de riesgo alto, no pérdida de carrera.
    if lost: level,points,status='Alto',3,'Pérdida de carrera (regla)'
    elif critical: level,points,status='Alto',2,'Última oportunidad de matrícula'
    elif total>=3: level,points,status='Alto',2,'Reprobaciones acumuladas'
    elif missing: level,points,status='Sin evaluar',0,'Récord incompleto'
    elif total: level,points,status='Medio',1,'Antecedentes de reprobación'
    else: level,points,status='Bajo',0,'Sin reprobaciones registradas'
    return {'nivel_orientativo':level,'puntos':points,'max_puntos':3,
            'max_intentos':maximum,'max_pendientes':active_max,'total_reprobaciones':total,'materias_reprobadas_distintas':distinct,
            'perdida_carrera':lost,'perdida_semestre':lost,'situacion':status,'semestres_pendientes':missing,
            'materias_criticas':[{'materia':names[k],'intentos':v,'estado':states[k]} for k,v in sorted(counts.items()) if v],
            'metodo':'Récord académico v2: reprobaciones históricas y límite de tres matrículas por materia (NO IA)'}

def decode_record(value):
    return json.loads(value) if value else []

def record_summary(row):
    data=dict(row)
    record=AcademicRecord(semestre=data['semestre'],record_academico=decode_record(data.get('record_academico')))
    result=assess(record)
    for k in ('promedio','asistencia','materias','riesgo_anterior'): data.pop(k,None)
    data.update(record_academico=record.model_dump()['record_academico'],**result)
    data['riesgo']=result['nivel_orientativo']
    return data

def record_text(entries):
    return '; '.join(f"{e['semestre']} | {e['materia']} | {e['matricula']} | {e['estado']}" if e.get('estado') else f"{e['semestre']} | {e['materia']} | {e['intentos']}" for e in entries)
