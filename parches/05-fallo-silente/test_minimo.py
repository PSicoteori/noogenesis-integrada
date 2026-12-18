# 26-dic (claude): prueba del parche 05. `_fallo_silente` está copiado del diff, con
# `_anotar` y el reloj inyectados para poder probarlo sin el módulo real.

import json


def _fallo_silente(ruta, donde, e, _anotar, ahora="2025-12-26T12:00:00"):  # copiado del parche 05
    try:
        _anotar(ruta, {"donde": donde, "error": f"{type(e).__name__}: {e}", "cuando": ahora})
    except Exception:
        pass


def anotar_jsonl(ruta, dato):
    with open(ruta, "a", encoding="utf-8") as f:
        f.write(json.dumps(dato, ensure_ascii=False) + "\n")


def test_deja_rastro_del_fallo(tmp="/tmp/test_fallo_silente.jsonl"):
    try:
        open(tmp, "w").close()
    except OSError:
        tmp = None
    assert tmp, "no hay /tmp para la prueba"
    _fallo_silente(tmp, "eco_y_publica", ValueError("ESTADO_VIVO no era json"), anotar_jsonl)
    linea = json.loads(open(tmp, encoding="utf-8").read().splitlines()[-1])
    assert linea["donde"] == "eco_y_publica"
    assert linea["error"] == "ValueError: ESTADO_VIVO no era json"
    assert linea["cuando"].startswith("2025-12-26")


def test_nunca_tumba_a_quien_llama(tmp="/tmp/test_fallo_silente2.jsonl"):
    def anotar_roto(ruta, dato):
        raise OSError("disco lleno")

    try:
        open(tmp, "w").close()
    except OSError:
        pass
    _fallo_silente(tmp, "campos_de_turno", KeyError("x"), anotar_roto)  # no debe levantar


if __name__ == "__main__":
    test_deja_rastro_del_fallo()
    test_nunca_tumba_a_quien_llama()
    print("ok: parche 05 (_fallo_silente)")
