"""
03 — Ejecución con Threads
===========================
Usamos ThreadPoolExecutor para paralelizar tareas.

  IO con threads  → ⚡ funciona (GIL se libera durante IO)
  CPU con threads → 🐢 sin mejora (GIL impide paralelismo)

Aquí es donde el GIL se hace visible como problema.
"""

from concurrent.futures import ThreadPoolExecutor
from utils import (
    header,
    section,
    summary,
    speedup,
    speedup_value,
    timed,
    interpreter_info,
    simular_io,
    simular_cpu,
)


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


def main():
    header("EJECUCIÓN CON THREADS (ThreadPoolExecutor)")
    interpreter_info()

    section("DEMO 1: Threads — IO-bound")
    io_con_threads()
    print("⚡ ¡Funciona! time.sleep() libera el GIL → otros threads avanzan.")

    section("DEMO 2: Threads — CPU-bound")
    cpu_secuencial()
    cpu_con_threads()

    s = speedup(cpu_secuencial.elapsed, cpu_con_threads.elapsed)
    print(f"📊 Speedup: {s}")

    if speedup_value(cpu_secuencial.elapsed, cpu_con_threads.elapsed) < 1.5:
        print("🐢 Sin mejora — el GIL impide paralelismo real.")
        print("   Aunque hay múltiples threads, solo uno ejecuta bytecode a la vez.")
    else:
        print("🚀 ¡Hay mejora! (probablemente estás en free-threaded Python)")

    summary([
        ("IO con threads:", f"{io_con_threads.elapsed:.2f}s  ← ⚡ GIL se libera en IO"),
        ("CPU secuencial:", f"{cpu_secuencial.elapsed:.2f}s"),
        ("CPU con threads:", f"{cpu_con_threads.elapsed:.2f}s  ← 🐢 GIL bloquea"),
        ("Speedup CPU:", s),
        ("", ""),
        ("💡", "El GIL impide paralelismo CPU con threads."),
        ("→", "Para paralelismo real → 04_no_gil.py"),
    ])


if __name__ == "__main__":
    main()
