# 26-dic (claude): prueba del parche 04. Las dos versiones del corazón de
# sin_cita_impertinente están copiadas aquí (vieja y nueva), con C/PV sustituidos por un
# predicado es_impertinente. El caso que motivó el parche: la frase impertinente aparece
# TAMBIÉN dentro de una frase buena anterior.

import re

BUENA = "Recuerda que La Isla de Pascua lo sugiere. Luego sigue."
IMP = "La Isla de Pascua lo sugiere."
R = BUENA + " " + IMP  # la 3.ª frase es idéntica al interior de la 1.ª

es_impertinente = lambda f: f == IMP


def vieja(r):  # copia del comportamiento anterior (replace por texto)
    out, quitadas = r, 0
    for f in re.split(r"(?<=[.!?])\s+", r.strip()):
        if es_impertinente(f):
            out, quitadas = out.replace(f, "", 1), quitadas + 1
    out = re.sub(r"[ \t]{2,}", " ", out).strip()
    return out[:1].upper() + out[1:], quitadas


def nueva(r):  # copiado del parche 04 (índices y reconstrucción)
    frs = re.split(r"(?<=[.!?])\s+", r.strip())
    quedan, quitadas = [True] * len(frs), 0
    for i, f in enumerate(frs):
        if es_impertinente(f):
            quedan[i], quitadas = False, quitadas + 1
    if not quitadas:
        return r, 0
    out = re.sub(r"[ \t]{2,}", " ", " ".join(f for f, q in zip(frs, quedan) if q)).strip()
    if not re.search(r"\w{3,}", re.sub(r"\([^)]*\)", "", out)):
        return r, 0
    return out[:1].upper() + out[1:], quitadas


def test_la_vieja_mangeaba_la_frase_buena():
    out, n = vieja(R)
    assert "Recuerda que La Isla" not in out, out  # la buena quedó destrozada: «Recuerda que  Luego sigue.»
    assert IMP in out, out                          # y la impertinente sobrevivió


def test_la_nueva_quita_solo_la_evaluada():
    out, n = nueva(R)
    assert n == 1, n
    assert out == "Recuerda que La Isla de Pascua lo sugiere. Luego sigue.", out


def test_sin_impertinentes_no_cambia_nada():
    r, n = nueva(BUENA)
    assert (r, n) == (BUENA, 0)


if __name__ == "__main__":
    test_la_vieja_mangeaba_la_frase_buena()
    test_la_nueva_quita_solo_la_evaluada()
    test_sin_impertinentes_no_cambia_nada()
    print("ok: parche 04 (citas por índice)")
