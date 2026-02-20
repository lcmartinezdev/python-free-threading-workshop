"""
utils.py — Utilidades compartidas para la charla
=================================================
Contiene:
  - Funciones de trabajo (IO y CPU)
  - Context manager para medir tiempo
  - Helpers de impresión para la demo
"""

import asyncio
import math
import os
import sys
import time
from contextlib import contextmanager


# ---------------------------------------------------------------------------
# Medición de tiempo
# ---------------------------------------------------------------------------


@contextmanager
def timer(label: str):
    """Context manager que mide y muestra el tiempo de un bloque.

    Uso:
        with timer("mi operación") as t:
            hacer_algo()
        print(t.elapsed)  # acceder al tiempo después
    """
    t = _TimerResult()
    print(f"\n⏳ {label}...")
    start = time.perf_counter()
    try:
        yield t
    finally:
        t.elapsed = time.perf_counter() - start
        print(f"⏱️  {label}: {t.elapsed:.2f}s")


class _TimerResult:
    """Almacena el resultado de un timer para usarlo después."""

    elapsed: float = 0.0


def timed(label: str):
    """Decorador que mide y muestra el tiempo de una función.

    Uso:
        @timed("mi operación")
        def hacer_algo():
            ...

        resultado = hacer_algo()
        print(hacer_algo.elapsed)  # acceder al tiempo después
    """

    def decorator(func):
        def wrapper(*args, **kwargs):
            print(f"\n⏳ {label}...")
            start = time.perf_counter()
            result = func(*args, **kwargs)
            wrapper.elapsed = time.perf_counter() - start
            print(f"⏱️  {label}: {wrapper.elapsed:.2f}s")
            return result

        wrapper.elapsed = 0.0
        return wrapper

    return decorator


def timed_async(label: str):
    """Decorador async que mide y muestra el tiempo de una corrutina.

    Uso:
        @timed_async("mi operación")
        async def hacer_algo():
            ...

        resultado = await hacer_algo()
        print(hacer_algo.elapsed)
    """

    def decorator(func):
        async def wrapper(*args, **kwargs):
            print(f"\n⏳ {label}...")
            start = time.perf_counter()
            result = await func(*args, **kwargs)
            wrapper.elapsed = time.perf_counter() - start
            print(f"⏱️  {label}: {wrapper.elapsed:.2f}s")
            return result

        wrapper.elapsed = 0.0
        return wrapper

    return decorator


# ---------------------------------------------------------------------------
# Impresión
# ---------------------------------------------------------------------------

W = 60  # ancho de las líneas


def header(title: str):
    """Imprime un encabezado principal."""
    print("=" * W)
    print(title)
    print("=" * W)


def section(title: str):
    """Imprime un separador de sección."""
    print(f"\n{'─' * W}")
    print(title)
    print("─" * W)


def summary(rows: list[tuple[str, str]]):
    """Imprime un bloque de resumen con pares label-valor."""
    print(f"\n{'=' * W}")
    print("RESUMEN")
    print("=" * W)
    for label, value in rows:
        print(f"  {label:<25} {value}")
    print()


def speedup_value(seq_time: float, parallel_time: float) -> float:
    """Calcula el speedup como valor numérico."""
    if parallel_time <= 0:
        return 0.0
    return seq_time / parallel_time


def speedup(seq_time: float, parallel_time: float) -> str:
    """Formatea un speedup como string."""
    return f"{speedup_value(seq_time, parallel_time):.2f}x"


def is_gil_enabled() -> bool | None:
    """Retorna True si GIL activo, False si desactivado, None si no aplica."""
    try:
        return sys._is_gil_enabled()
    except AttributeError:
        return None


def interpreter_info():
    """Imprime información del intérprete y estado del GIL."""
    print(f"🐍 Python: {sys.version}")
    print(f"💻 CPUs: {os.cpu_count()}")

    gil = is_gil_enabled()
    if gil is None:
        print("🔒 GIL: siempre activo (build estándar)")
    elif gil:
        print("🔒 GIL: activo")
    else:
        print("🚀 GIL: DESACTIVADO — paralelismo real habilitado")


# ---------------------------------------------------------------------------
# Funciones de trabajo — Síncronas
# ---------------------------------------------------------------------------


def simular_io(task_id: int, seconds: float = 1.0) -> str:
    """Simula IO con time.sleep (libera el GIL mientras espera)."""
    print(f"  [IO-{task_id}] Iniciando...")
    time.sleep(seconds)
    print(f"  [IO-{task_id}] ¡Listo!")
    return f"resultado-io-{task_id}"


def simular_cpu(task_id: int, n: int = 6_000_000) -> int:
    """Cómputo pesado: cuenta primos hasta n (NO libera el GIL)."""
    print(f"  [CPU-{task_id}] Calculando primos hasta {n:,}...")
    count = 0
    for num in range(2, n):
        if _is_prime(num):
            count += 1
    print(f"  [CPU-{task_id}] Encontré {count:,} primos")
    return count


# ---------------------------------------------------------------------------
# Funciones de trabajo — Asíncronas
# ---------------------------------------------------------------------------


async def simular_io_async(task_id: int, seconds: float = 1.0) -> str:
    """Simula IO con asyncio.sleep (cede el control al event loop)."""
    print(f"  [IO-{task_id}] Iniciando...")
    await asyncio.sleep(seconds)  # ← cede el control
    print(f"  [IO-{task_id}] ¡Listo!")
    return f"resultado-io-{task_id}"


async def simular_cpu_async(task_id: int, n: int = 6_000_000) -> int:
    """Cómputo pesado como corrutina (NO cede el control)."""
    print(f"  [CPU-{task_id}] Calculando primos hasta {n:,}...")
    count = 0
    for num in range(2, n):
        if _is_prime(num):
            count += 1
    print(f"  [CPU-{task_id}] Encontré {count:,} primos")
    return count


# ---------------------------------------------------------------------------
# Interno
# ---------------------------------------------------------------------------


def _is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    for i in range(3, int(math.isqrt(n)) + 1, 2):
        if n % i == 0:
            return False
    return True
