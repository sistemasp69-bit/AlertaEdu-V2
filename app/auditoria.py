from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse
from uuid import uuid4
from datetime import datetime, timezone
import logging
from starlette.concurrency import run_in_threadpool

router=APIRouter(prefix='/api/auditoria')
conn=None
log=logging.getLogger(__name__)

DDL=[
    """CREATE TABLE IF NOT EXISTS public.audit_events (
       event_id TEXT PRIMARY KEY, request_id TEXT NOT NULL,
       occurred_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
       actor TEXT NOT NULL, role TEXT NOT NULL, method TEXT NOT NULL,
       route TEXT NOT NULL, phase TEXT NOT NULL, status INTEGER)""",
    "ALTER TABLE public.audit_events ENABLE ROW LEVEL SECURITY",
    "REVOKE ALL ON public.audit_events FROM anon, authenticated, PUBLIC",
    "CREATE INDEX IF NOT EXISTS audit_events_time_idx ON public.audit_events (occurred_at DESC)",
    """CREATE OR REPLACE FUNCTION public.audit_events_no_change() RETURNS trigger
       LANGUAGE plpgsql SET search_path = pg_catalog AS $$ BEGIN
       RAISE EXCEPTION 'Audit log is append-only'; END; $$""",
    "REVOKE ALL ON FUNCTION public.audit_events_no_change() FROM PUBLIC, anon, authenticated",
    "DROP TRIGGER IF EXISTS audit_no_change ON public.audit_events",
    """CREATE TRIGGER audit_no_change BEFORE UPDATE OR DELETE OR TRUNCATE
       ON public.audit_events FOR EACH STATEMENT EXECUTE FUNCTION public.audit_events_no_change()"""
]

def configure(factory):
    global conn
    conn=factory

def initialize():
    with conn() as c:
        for sql in DDL: c.execute(sql)
        r=c.execute("SELECT COUNT(*) AS n FROM public.audit_events").fetchone()
        print('Tabla de auditoria disponible. Eventos:',r['n'])

def record(rid, actor, role, method, route, phase, status=None):
    with conn() as c:
        c.execute("INSERT INTO public.audit_events(event_id,request_id,actor,role,method,route,phase,status) VALUES (?,?,?,?,?,?,?,?)",
                  (uuid4().hex,rid,actor,role,method,route,phase,status))

def install(app, session_lookup):
    @app.middleware('http')
    async def audit_requests(request, call_next):
        path=request.url.path
        if not path.startswith('/api/') or path.startswith('/api/auth/') or path in ('/api/health','/api/project'):
            return await call_next(request)
        auth=await run_in_threadpool(session_lookup,request)
        if not auth:
            return await call_next(request)
        rid=uuid4().hex
        # No bodies, query strings, cookies, passwords or prediction outputs.
        args=(rid,auth['username'],auth['role'],request.method,path[:300])
        try:
            await run_in_threadpool(record,*args,'SOLICITUD')
        except Exception:
            log.exception('Audit preflight unavailable')
            return JSONResponse({'detail':'Auditoria no disponible; operacion no iniciada'},status_code=503)
        try:
            response=await call_next(request)
        except Exception:
            try: await run_in_threadpool(record,*args,'RESULTADO',500)
            except Exception: log.exception('Audit result unavailable')
            raise
        try: await run_in_threadpool(record,*args,'RESULTADO',response.status_code)
        except Exception: log.exception('Audit result unavailable; request already processed')
        return response

@router.get('/eventos')
def events(request: Request, limit: int=100, offset: int=0):
    if request.state.user['role']!='Administrador':
        raise HTTPException(403,'Solo administrador')
    if not 1<=limit<=200 or offset<0: raise HTTPException(422,'Paginacion invalida')
    with conn() as c:
        rows=c.execute("SELECT event_id,request_id,occurred_at,actor,role,method,route,phase,status FROM public.audit_events ORDER BY occurred_at DESC,event_id DESC LIMIT ? OFFSET ?",(limit,offset)).fetchall()
        return {'items':[dict(r) for r in rows]}
