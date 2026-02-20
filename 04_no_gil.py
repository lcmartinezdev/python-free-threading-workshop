"""
04 — Free-Threaded Python (Sin GIL) 🚀
========================================
El MISMO código de threads, pero ejecutado con el build free-threaded.

Comandos para comparar:

    uv run --python=3.14  04_no_gil.py            # Con GIL
    uv run --python=3.14t 04_no_gil.py            # Sin GIL 🚀
    PYTHON_GIL=1 uv run --python=3.14t 04_no_gil.py  # Forzar GIL

⚠️  PYTHON_GIL=0 solo funciona en el free-threaded build (3.14t).
    En un Python normal, esa variable NO hace nada.
"""

from concurrent.futures import ThreadPoolExecutor
from utils import (
    W,
    header,
    section,
    speedup,
    speedup_value,
    timed,
    interpreter_info,
    is_gil_enabled,
    simular_io,
    simular_cpu,
)


@timed("IO secuencial (6 tareas)")
def io_secuencial():
    simular_io(1)
    simular_io(2)
    simular_io(3)
    simular_io(4)
    simular_io(5)
    simular_io(6)


@timed("IO con 6 threads")
def io_con_threads():
    with ThreadPoolExecutor(max_workers=6) as pool:
        pool.submit(simular_io, 1)
        pool.submit(simular_io, 2)
        pool.submit(simular_io, 3)
        pool.submit(simular_io, 4)
        pool.submit(simular_io, 5)
        pool.submit(simular_io, 6)


@timed("CPU secuencial (6 tareas)")
def cpu_secuencial():
    simular_cpu(1)
    simular_cpu(2)
    simular_cpu(3)
    simular_cpu(4)
    simular_cpu(5)
    simular_cpu(6)


@timed("CPU con 6 threads")
def cpu_con_threads():
    with ThreadPoolExecutor(max_workers=6) as pool:
        pool.submit(simular_cpu, 1)
        pool.submit(simular_cpu, 2)
        pool.submit(simular_cpu, 3)
        pool.submit(simular_cpu, 4)
        pool.submit(simular_cpu, 5)
        pool.submit(simular_cpu, 6)


def print_results_table(io_seq: float, io_thr: float, cpu_seq: float, cpu_thr: float):
    """Imprime la tabla de resultados del benchmark."""
    io_s = speedup(io_seq, io_thr)
    cpu_s = speedup(cpu_seq, cpu_thr)

    print(f"\n{'=' * W}")
    print("RESULTADOS")
    print("=" * W)
    print()
    print(f"  {'Escenario':<20} {'Secuencial':>12} {'Threads':>12} {'Speedup':>10}")
    print(f"  {'─' * 20} {'─' * 12} {'─' * 12} {'─' * 10}")
    print(f"  {'IO-bound':<20} {io_seq:>11.2f}s {io_thr:>11.2f}s {io_s:>10}")
    print(f"  {'CPU-bound':<20} {cpu_seq:>11.2f}s {cpu_thr:>11.2f}s {cpu_s:>10}")
    print()


def print_conclusion(cpu_seq: float, cpu_thr: float):
    """Imprime la conclusión basada en el estado del GIL y speedup."""
    gil = is_gil_enabled()
    cpu_speedup = speedup_value(cpu_seq, cpu_thr)

    if gil is False and cpu_speedup > 1.5:
        print("🚀 ¡PARALELISMO REAL! Sin GIL, los threads CPU corren en paralelo.")
    elif gil is False:
        print("⚠️  GIL desactivado pero poco speedup (pocas CPUs o overhead).")
    else:
        print("🔒 Con GIL activo, CPU-bound NO mejora con threads.")
        print("   Prueba: uv run --python=3.14t 04_no_gil.py")


def print_commands():
    """Imprime los comandos para comparar ejecuciones."""
    print()
    print("─" * W)
    print("COMANDOS PARA COMPARAR:")
    print("─" * W)
    print("  uv run --python=3.14  04_no_gil.py              # Con GIL")
    print("  uv run --python=3.14t 04_no_gil.py              # Sin GIL 🚀")
    print("  PYTHON_GIL=1 uv run --python=3.14t 04_no_gil.py # Forzar GIL")
    print()


def main():
    header("FREE-THREADED PYTHON — BENCHMARK")
    interpreter_info()

    section("📡 BENCHMARK IO-BOUND")
    io_secuencial()
    io_con_threads()

    section("🧮 BENCHMARK CPU-BOUND")
    cpu_secuencial()
    cpu_con_threads()

    print_results_table(
        io_secuencial.elapsed,
        io_con_threads.elapsed,
        cpu_secuencial.elapsed,
        cpu_con_threads.elapsed,
    )
    print_conclusion(cpu_secuencial.elapsed, cpu_con_threads.elapsed)
    print_commands()


if __name__ == "__main__":
    main()
