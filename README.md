# 🐍 Python Asíncrono: Del GIL al Paralelismo Real

> Charla con código en vivo, demostrando cómo el nuevo build free-threaded de Python 3.14 permite paralelismo real sin el GIL.

---

## Requisitos previos

```bash
# Instalar uv (si no lo tienes)
# https://docs.astral.sh/uv/getting-started/installation/
curl -LsSf https://astral.sh/uv/install.sh | sh

# Instalar Python 3.14 (build normal + free-threaded)
uv python install 3.14
uv python install 3.14t

# Verificar instalación
uv run --python=3.14  python -VV
uv run --python=3.14t python -VV
# El segundo debe mostrar: "free-threading build"
```

---

## 1. Hello World + Setup

Verificar que todo funciona:

```bash
uv run --python=3.14 python -c "print('¡Hola desde Python!')"
```

---

## 2. Ejecución Síncrona — `01_sync.py`

Dos funciones base que usaremos toda la charla:
- `simular_io()` — simula IO con `time.sleep()`
- `simular_cpu()` — cuenta números primos (CPU intensivo)

Ejecutamos todo secuencialmente y medimos el tiempo.

```bash
uv run --python=3.14 01_sync.py
```

**Resultado esperado:** todo es lento porque se ejecuta una cosa después de otra.

---

## 3. Ejecución Asíncrona — `02_async.py`

### Conceptos clave
- **Corrutina**: función `async def` que puede pausarse con `await`
- **Event loop**: motor que decide cuál corrutina continúa cuando una se pausa
- **`await`**: punto donde la corrutina cede el control

### Idea central
> asyncio **NO** ejecuta cosas en paralelo. Ejecuta concurrentemente en **un solo thread**, aprovechando tiempos muertos de IO.

### Demo progresiva

```bash
uv run --python=3.14 02_async.py
```

1. `await` secuencial → sin mejora (igual que síncrono)
2. `asyncio.gather()` IO → ⚡ mejora notable
3. `asyncio.gather()` CPU → 🐢 sin mejora

### ¿Por qué?
- `asyncio.sleep()` cede el control → el event loop corre otra tarea
- `simular_cpu()` nunca cede el control → bloquea el event loop
- asyncio corre en **un solo thread** → el GIL ni siquiera es relevante aquí

---

## 4. Threads y el GIL — `03_threads.py`

Usamos `ThreadPoolExecutor` para ejecutar tareas en threads reales del sistema operativo.

```bash
uv run --python=3.14 03_threads.py
```

### Resultado esperado
- IO con threads → ⚡ funciona bien (el GIL se libera durante `time.sleep()`)
- CPU con threads → 🐢 sin mejora (speedup ~1.0x)

### ¿Qué es el GIL?
- **Global Interpreter Lock**: un mutex en CPython que permite que solo un thread ejecute bytecode Python a la vez
- Simplifica la gestión de memoria (reference counting)
- Existe desde 1992, cuando las PCs tenían un solo core

### ¿Por qué no afecta IO?
- Cuando un thread hace IO, **libera el GIL** mientras espera
- Otros threads pueden ejecutar bytecode durante esa espera

### ¿Por qué bloquea CPU?
- El cómputo puro **nunca libera el GIL** voluntariamente
- Los threads se turnan forzadamente (~5ms) pero no hay paralelismo real

---

## 5. Free-Threaded Python 🚀 — `04_no_gil.py`

### ¿Qué es?
Un **build alternativo** de CPython donde el GIL está desactivado:
- Python 3.13: experimental
- Python 3.14: oficialmente soportado (PEP 779), pero NO es el build por defecto

### Demo: comparar con y sin GIL

```bash
# Con GIL (build normal)
uv run --python=3.14  04_no_gil.py

# Sin GIL (free-threaded build) 🚀
uv run --python=3.14t 04_no_gil.py

# Forzar GIL en el free-threaded build (para comparar)
PYTHON_GIL=1 uv run --python=3.14t 04_no_gil.py
```

### Resultado esperado
CPU-bound con threads pasa de ~1.0x speedup a ~Nx speedup (donde N ≈ número de cores).

### ⚠️ Cosas importantes para mencionar
- `PYTHON_GIL=0` solo funciona en el free-threaded build (`3.14t`), en un Python normal no hace nada
- Algunas extensiones C no compatibles pueden re-activar el GIL automáticamente
- Hay un ~10% de overhead en ejecución single-threaded vs el build normal
- El ecosistema de paquetes todavía se está adaptando

---

## 6. Comparativa Final

| Escenario | IO-Bound | CPU-Bound |
|---|---|---|
| Síncrono | 🐢 Secuencial | 🐢 Secuencial |
| `asyncio.gather()` | ⚡ Concurrente | 🐢 Sin mejora (un solo thread) |
| Threads (con GIL) | ⚡ Concurrente | 🐢 Sin mejora (GIL bloquea) |
| Threads (sin GIL) | ⚡ Concurrente | 🚀 Paralelo real |

### En una frase
- **asyncio** → concurrencia cooperativa para IO, un solo thread
- **threads + GIL** → concurrencia para IO, no paralelismo CPU
- **threads sin GIL** → paralelismo real para IO y CPU

---

## 7. Preguntas 🙋

### Links de referencia
- [PEP 703 — Making the GIL Optional](https://peps.python.org/pep-0703/)
- [PEP 779 — Criteria for supported status](https://peps.python.org/pep-0779/)
- [Free-Threading Guide (comunidad)](https://py-free-threading.github.io/)
- [Python docs: Free-Threading](https://docs.python.org/3/howto/free-threading-python.html)
- [uv: Python versions](https://docs.astral.sh/uv/concepts/python-versions/)
