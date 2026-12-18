# 26-dic (claude): prueba del parche 06. `mutar_estado_vivo` está copiado del diff, con las
# rutas inyectables para poder probarlo sin el módulo real (flock incluido: corre en Linux).

import json
import os
from pathlib import Path


def mutar_estado_vivo(ruta, candado, mutador):  # copiado del parche 06 (rutas como parámetros)
    import fcntl
    with open(candado, "w") as c:
        fcntl.flock(c, fcntl.LOCK_EX)
        try:
            d = json.loads(Path(ruta).read_text(encoding="utf-8"))
        except Exception:
            d = {}
        mutador(d)
        tmp = Path(ruta).with_suffix(".tmp")
        tmp.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, Path(ruta))


def nuevo_escenario(tmp="/tmp/test_estado_vivo"):
    d = Path(tmp)
    d.mkdir(exist_ok=True)
    return d / "estado_vivo.json", d / "is_estado_vivo.lock"


def test_dos_mutaciones_se_acumulan():
    ruta, candado = nuevo_escenario()
    mutar_estado_vivo(ruta, candado, lambda d: d.update(turno={"pasos": ["uno"]}))
    mutar_estado_vivo(ruta, candado, lambda d: d["turno"]["pasos"].append("dos"))
    d = json.loads(ruta.read_text(encoding="utf-8"))
    assert d["turno"]["pasos"] == ["uno", "dos"]


def test_archivo_corrupto_empieza_limpio():
    ruta, candado = nuevo_escenario()
    ruta.write_text("{esto no es json", encoding="utf-8")
    mutar_estado_vivo(ruta, candado, lambda d: d.update(ultimo="ok"))
    d = json.loads(ruta.read_text(encoding="utf-8"))
    assert d == {"ultimo": "ok"}


def test_no_deja_tmp_atras():
    ruta, candado = nuevo_escenario()
    mutar_estado_vivo(ruta, candado, lambda d: None)
    assert not ruta.with_suffix(".tmp").exists(), "el .tmp debió convertirse en el archivo"
    assert ruta.exists()


def test_la_voz_no_pisa_entre_lectura_y_escritura():
    # Con la versión sin candado, esto era posible: leer, que la voz escriba, y pisarla.
    ruta, candado = nuevo_escenario()
    mutar_estado_vivo(ruta, candado, lambda d: d.update(turno={"quien": "texto"}))

    def voz_intenta_pisar(d):  # bajo el mismo candado, ve lo del texto y lo conserva
        d.setdefault("turno", {})["voz_vio"] = d["turno"]["quien"]
        d["turno"]["quien"] = "voz"

    mutar_estado_vivo(ruta, candado, voz_intenta_pisar)
    d = json.loads(ruta.read_text(encoding="utf-8"))
    assert d["turno"] == {"quien": "voz", "voz_vio": "texto"}


if __name__ == "__main__":
    test_dos_mutaciones_se_acumulan()
    test_archivo_corrupto_empieza_limpio()
    test_no_deja_tmp_atras()
    test_la_voz_no_pisa_entre_lectura_y_escritura()
    print("ok: parche 06 (mutar_estado_vivo)")
