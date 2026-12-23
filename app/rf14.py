from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field
import json
from app.record_academico import record_summary, subject_key

router = APIRouter(prefix="/api/rf14")
conn = None

def configure(factory):
    global conn
    conn = factory

def require(request, roles):
    u = request.state.user
    if u["role"] not in roles:
        raise HTTPException(403, "Acceso no autorizado")
    return u

class Assignment(BaseModel):
    username: str = Field(min_length=3, max_length=40)
    student_id: str = Field(min_length=1, max_length=100)
    materia: str = Field(default="", max_length=150)

@router.get("/assignments")
def assignments(request: Request):
    require(request, ("Administrador",))
    with conn() as c:
        return {"students": [dict(r) for r in c.execute("SELECT username,student_id FROM student_accounts ORDER BY username").fetchall()],
                "teachers": [dict(r) for r in c.execute("SELECT username,student_id,materia FROM teacher_assignments ORDER BY username,student_id,materia").fetchall()]}

@router.post("/assignments")
def assign(request: Request, data: Assignment):
    require(request, ("Administrador",))
    with conn() as c:
        u = c.execute("SELECT role FROM users WHERE username=? AND active=1", (data.username,)).fetchone()
        if not u or u["role"] not in ("Docente", "Estudiante"):
            raise HTTPException(422, "Selecciona un usuario activo de tipo Docente o Estudiante")
        if not c.execute("SELECT id FROM students WHERE id=?", (data.student_id,)).fetchone():
            raise HTTPException(404, "Codigo academico inexistente")
        if u["role"] == "Estudiante":
            other = c.execute("SELECT username FROM student_accounts WHERE student_id=?", (data.student_id,)).fetchone()
            if other and other["username"] != data.username:
                raise HTTPException(409, "Expediente ya vinculado a otra cuenta")
            c.execute("INSERT INTO student_accounts(username,student_id) VALUES (?,?) ON CONFLICT(username) DO UPDATE SET student_id=EXCLUDED.student_id", (data.username,data.student_id))
        else:
            if not data.materia.strip(): raise HTTPException(422, "Escribe la materia asignada")
            c.execute("INSERT INTO teacher_assignments(username,student_id,materia) VALUES (?,?,?) ON CONFLICT DO NOTHING", (data.username,data.student_id,data.materia.strip()))
    return {"ok":True}

@router.delete("/assignments")
def unassign(request: Request, data: Assignment):
    require(request, ("Administrador",))
    with conn() as c:
        if data.materia:
            c.execute("DELETE FROM teacher_assignments WHERE username=? AND student_id=? AND materia=?", (data.username,data.student_id,data.materia))
        else:
            c.execute("DELETE FROM student_accounts WHERE username=? AND student_id=?", (data.username,data.student_id))
    return {"ok":True}

@router.get("/portal")
def portal(request: Request):
    u = require(request, ("Estudiante","Docente","Directivo"))
    with conn() as c:
        if u["role"] == "Directivo":
            rows = c.execute("SELECT carrera, riesgo, COUNT(*) AS total FROM students GROUP BY carrera,riesgo ORDER BY carrera,riesgo").fetchall()
            # Do not expose small cohorts or small risk cells.
            grouped = {}
            for r in rows:
                grouped.setdefault(r["carrera"], {})[r["riesgo"]] = r["total"]
            result=[]
            for career, counts in grouped.items():
                if sum(counts.values()) < 5: continue
                # Suppress the whole breakdown if any nonzero cell is small.
                result.append({"carrera":career,"total":sum(counts.values()),"riesgos":counts if all(v>=5 for v in counts.values()) else None})
            return {"role":u["role"],"items":result}
        if u["role"] == "Estudiante":
            row = c.execute("SELECT s.id,s.nombre,s.carrera,s.semestre,s.record_academico,s.riesgo FROM students s JOIN student_accounts a ON a.student_id=s.id WHERE a.username=?",(u["username"],)).fetchone()
            if not row: return {"role":u["role"],"items":[]}
            d=record_summary(row)
            return {"role":u["role"],"items":[d]}
        rows = c.execute("SELECT s.id,s.nombre,s.carrera,s.semestre,s.record_academico,a.materia FROM students s JOIN teacher_assignments a ON a.student_id=s.id WHERE a.username=? ORDER BY s.id,a.materia",(u["username"],)).fetchall()
        items=[]
        for row in rows:
            d=record_summary(row)
            entries=d.pop('record_academico')
            subject=subject_key(d['materia'])
            items.append({k:d[k] for k in ('id','nombre','carrera','semestre','materia')} | {
                'intentos':sum(x['intentos'] for x in entries if subject_key(x['materia'])==subject),
                'historial_incompleto':bool(d['semestres_pendientes'])})
        return {"role":u["role"],"items":items}

