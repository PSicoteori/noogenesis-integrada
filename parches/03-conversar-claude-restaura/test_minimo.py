# 26-dic (claude): prueba del parche 03. El esqueleto try/finally está copiado del diff
# (función `restaura`); la consola de IS se sustituye por un `trabajo()` que puede fallar.

def restaura(env, estado, trabajo):  # copiado del parche 03 (solo la parte de entorno y global)
    vieja, sin_publicar = estado["CONVERSACIONES"], env.get("IS_NO_PUBLICAR")
    env["IS_NO_PUBLICAR"] = "1"
    estado["CONVERSACIONES"] = "texto/conversaciones_claude"
    try:
        trabajo()
    finally:
        estado["CONVERSACIONES"] = vieja
        if sin_publicar is None:
            env.pop("IS_NO_PUBLICAR", None)
        else:
            env["IS_NO_PUBLICAR"] = sin_publicar


def test_restaura_si_todo_va_bien():
    env, estado = {}, {"CONVERSACIONES": "texto/conversaciones"}
    restaura(env, estado, lambda: None)
    assert estado["CONVERSACIONES"] == "texto/conversaciones"
    assert "IS_NO_PUBLICAR" not in env


def test_restaura_aunque_la_consola_se_caida():
    env, estado = {}, {"CONVERSACIONES": "texto/conversaciones"}

    def trabajo():
        raise RuntimeError("la consola se cae a mitad")

    try:
        restaura(env, estado, trabajo)
        raise AssertionError("tenía que propagar el fallo")
    except RuntimeError:
        pass
    assert estado["CONVERSACIONES"] == "texto/conversaciones", "la global quedó apuntando a conversaciones_claude"
    assert "IS_NO_PUBLICAR" not in env, "IS_NO_PUBLICAR quedó encendido: la consola dejaría de publicar en silencio"


def test_conserva_un_IS_NO_PUBLICAR_previo():
    env, estado = {"IS_NO_PUBLICAR": "1"}, {"CONVERSACIONES": "texto/conversaciones"}
    restaura(env, estado, lambda: None)
    assert env["IS_NO_PUBLICAR"] == "1", "un IS_NO_PUBLICAR que ya venía encendido no se apaga"


if __name__ == "__main__":
    test_restaura_si_todo_va_bien()
    test_restaura_aunque_la_consola_se_caida()
    test_conserva_un_IS_NO_PUBLICAR_previo()
    print("ok: parche 03 (conversar_con_claude restaura)")
