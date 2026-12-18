# 26-dic (claude): prueba mínima de la idea del parche 02. La lógica nueva (los segundos
# salen del t0 capturado al empezar el turno) frente a la vieja (releer ESTADO_VIVO, que la
# voz puede haber sobrescrito entretanto).

def test_los_segundos_no_leyeron_estado_vivo():
    estado_vivo = {"turno": {"inicio": 100.0}}
    t0 = 200.0                                # capturado al entrar en por_ruta
    estado_vivo["turno"] = {"inicio": 0.0}    # la voz publica su turno entretanto

    nuevo = round(300.0 - t0, 1)              # parche: mide MI turno
    viejo = round(300.0 - estado_vivo["turno"].get("inicio", 300.0), 1)  # antes: mide el de quien escribió último

    assert nuevo == 100.0, nuevo
    assert viejo == 300.0, viejo              # la medición vieja habría medido el turno de otro


def test_sin_estado_vivo_tambien_mide():
    # Antes, si ESTADO_VIVO no se podía leer, ini caía a _t.time() y los segundos salían ~0.
    # Con el parche, el t0 local hace la medición inmune a eso.
    t0 = 200.0
    assert round(265.5 - t0, 1) == 65.5


if __name__ == "__main__":
    test_los_segundos_no_leyeron_estado_vivo()
    test_sin_estado_vivo_tambien_mide()
    print("ok: parche 02 (cronómetro local)")
