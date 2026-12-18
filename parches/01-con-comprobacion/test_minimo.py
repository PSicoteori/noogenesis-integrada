# 26-dic (claude): prueba del parche 01. `con_comprobacion` está copiado del diff (marcado
# abajo) y `comprobar` entra inyectada, para probar el comportamiento sin el módulo real.

def con_comprobacion(op, r1, tz, comprobar):  # copiado del parche
    ck = comprobar(op, r1)
    if ck is not None:
        tz.paso(("comprobé ✓ " if ck[0] else "comprobé ✗ ") + ck[1])
        r1 += ("\n\n✓ Comprobado: " if ck[0] else "\n\n✗ No quedó hecho: ") + ck[1] + "."
    return ck, r1


class Tz:
    def __init__(self):
        self.pasos = []

    def paso(self, s):
        self.pasos.append(s)


def test_ok_anota_y_avisas():
    tz = Tz()
    ck, r = con_comprobacion("op", "respuesta", tz, lambda op, r1: (True, "quedó hecho"))
    assert ck == (True, "quedó hecho")
    assert tz.pasos == ["comprobé ✓ quedó hecho"]
    assert r == "respuesta\n\n✓ Comprobado: quedó hecho."


def test_mal_anota_y_avisas():
    tz = Tz()
    ck, r = con_comprobacion("op", "respuesta", tz, lambda op, r1: (False, "no quedó"))
    assert ck == (False, "no quedó")
    assert tz.pasos == ["comprobé ✗ no quedó"]
    assert r == "respuesta\n\n✗ No quedó hecho: no quedó."


def test_sin_comprobacion_no_toca_nada():
    tz = Tz()
    ck, r = con_comprobacion("op", "respuesta", tz, lambda op, r1: None)
    assert ck is None
    assert tz.pasos == []
    assert r == "respuesta"


if __name__ == "__main__":
    test_ok_anota_y_avisas()
    test_mal_anota_y_avisas()
    test_sin_comprobacion_no_toca_nada()
    print("ok: parche 01 (con_comprobacion)")
