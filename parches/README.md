# Parches a `is_escribir.py` — sesión del 26-dic

Seis mejoras propuestas al revisar el extracto del bucle principal (`consola()` y `main()`,
el paquete «nemotron»). Cada carpeta lleva `cambio.diff` (el cambio) y `test_minimo.py`
(prueba del comportamiento nuevo, ejecutable a secas: `python3 test_minimo.py`).

## Cómo aplicarlos

Los `.diff` están escritos contra el **extracto anonimizado del 26-dic**, no contra el
archivo real de IS: los números de línea son orientativos y puede hacer falta `patch -l`
o ajustar el contexto. En este orden:

1. `01-con-comprobacion` — refactor puro (M4): una sola copia del bloque de comprobación.
   La batería no debe mover ni una respuesta.
2. `02-cronometro-local` — bug (M1): los segundos del turno se medían releyendo
   `ESTADO_VIVO`, que la voz puede haber sobrescrito entre medias.
3. `03-conversar-claude-restaura` — bug (M6): la global `CONVERSACIONES` y
   `IS_NO_PUBLICAR` quedaban tocados para siempre tras un `--una`.
4. `04-citas-por-indice` — bug latente (M5): `out.replace(f, "", 1)` borraba la primera
   copia del texto, no la frase evaluada; podía mangear una frase buena y dejar la mala.
5. `05-fallo-silente` — observabilidad (M3): los `except Exception: pass` dejan rastro
   en `texto/fallos_silenciosos.jsonl`.
6. `06-estado-vivo-candado` — concurrencia (M2): la lectura-modificación-escritura de
   `ESTADO_VIVO` pasa por un ayudante con `flock` y `os.replace`.

## Qué medir antes de adoptar

01, 02, 03, 05 y 06 son verificables con sus tests. 04 debe correr además sobre la
batería real de respuestas para confirmar que no cambia nada que no deba (el test
mínimo demuestra el caso que motivó el parche, no la ausencia de regresión).

## Por qué los tests prueban copias

Este repositorio es el portal de IS; el módulo real no está aquí. Cada test contiene
el ayudante nuevo tal como queda en el diff (marcado con «copiado del parche»), para
probar su comportamiento sin el módulo. Al aplicar el parche en el árbol real,
conviene reescribir cada test para importar de `is_escribir.py` y borrar la copia.

## Queda fuera

M7 (una sola `separar_frases` compartida por los cuatro filtros de estilo): se propone
después de medir 04, porque toca a `sin_cita_impertinente` y conviene no solaparlos.
