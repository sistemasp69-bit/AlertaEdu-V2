
from pathlib import Path
import json
import argparse
from datetime import datetime
from app.main import conn, _parse_import

parser = argparse.ArgumentParser()
parser.add_argument("--aplicar", action="store_true")
args = parser.parse_args()

archivo = Path(
    "fuente_actualizaciones/estudiantes_corregidos.csv"
)

parsed, errors, _ = _parse_import(
    archivo.read_bytes(), archivo.name
)

if errors:
    raise SystemExit("Archivo invalido. No se modificaron datos.")

codigos = [s.id for _, s in parsed]

if len(codigos) != len(set(codigos)):
    raise SystemExit("Codigos duplicados. Operacion cancelada.")

reemplazo = "\ufffd"
cambios = []
omitidos = 0

with conn() as c:
    for _, estudiante in parsed:
        actual = c.execute(
            "SELECT * FROM students WHERE id=?",
            (estudiante.id,)
        ).fetchone()

        if actual is None:
            omitidos += 1
            continue

        if (
            actual["semestre"] != estudiante.semestre
            or abs(actual["promedio"] - estudiante.promedio) > 0.0001
            or abs(actual["asistencia"] - estudiante.asistencia) > 0.0001
        ):
            omitidos += 1
            continue

        nuevos = {}

        for campo in ("nombre", "carrera"):
            anterior = actual[campo]
            nuevo = getattr(estudiante, campo)

            if (
                reemplazo in anterior
                and reemplazo not in nuevo
                and len(anterior) == len(nuevo)
                and all(
                    a == b or a == reemplazo
                    for a, b in zip(anterior, nuevo)
                )
            ):
                nuevos[campo] = nuevo

        if reemplazo in actual["materias"]:
            anteriores = json.loads(actual["materias"])
            materias = [
                m.model_dump() for m in estudiante.materias
            ]

            if len(anteriores) == len(materias):
                compatibles = all(
                    a["nota"] == b["nota"]
                    and len(a["nombre"]) == len(b["nombre"])
                    and all(
                        x == y or x == reemplazo
                        for x, y in zip(a["nombre"], b["nombre"])
                    )
                    for a, b in zip(anteriores, materias)
                )

                if compatibles and all(
                    reemplazo not in m["nombre"]
                    for m in materias
                ):
                    nuevos["materias"] = json.dumps(
                        materias, ensure_ascii=False
                    )

        if nuevos:
            cambios.append({
                "id": estudiante.id,
                "antes": {
                    campo: actual[campo]
                    for campo in nuevos
                },
                "despues": nuevos
            })

    print("=== RESULTADO ===")
    print("Registros reparables:", len(cambios))
    print("Registros omitidos:", omitidos)

    if args.aplicar and cambios:
        carpeta = Path("respaldos_locales")
        carpeta.mkdir(exist_ok=True)

        respaldo = carpeta / (
            "caracteres_" +
            datetime.now().strftime("%Y%m%d_%H%M%S") +
            ".json"
        )

        respaldo.write_text(
            json.dumps(cambios, ensure_ascii=False, indent=2),
            encoding="utf-8"
        )

        for cambio in cambios:
            nuevos = cambio["despues"]

            campos = ", ".join(
                campo + "=?" for campo in nuevos
            )

            condiciones = " AND ".join(
                campo + "=?" for campo in nuevos
            )

            resultado = c.execute(
                f"UPDATE students SET {campos} "
                f"WHERE id=? AND {condiciones}",
                tuple(nuevos.values()) +
                (cambio["id"],) +
                tuple(cambio["antes"].values())
            )

            if resultado.rowcount != 1:
                raise RuntimeError(
                    "Registro modificado durante la reparacion"
                )

        print("Registros reparados:", len(cambios))
        print("Respaldo local creado:", respaldo)
    else:
        print("Modo diagnostico: no se modificaron datos.")
