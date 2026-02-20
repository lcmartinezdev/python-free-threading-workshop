"""
01 — Ejecución Síncrona (Base de comparación)
==============================================
Todo se ejecuta secuencialmente. Una cosa después de otra.
"""

from utils import header, section, summary, timed, simular_io, simular_cpu


@timed("6 tareas de IO")
def run_io_tasks():
    simular_io(1)
    simular_io(2)
    simular_io(3)
    simular_io(4)
    simular_io(5)
    simular_io(6)


@timed("6 tareas de cómputo")
def run_cpu_tasks():
    simular_cpu(1)
    simular_cpu(2)
    simular_cpu(3)
    simular_cpu(4)
    simular_cpu(5)
    simular_cpu(6)


def main():
    header("EJECUCIÓN SÍNCRONA (secuencial)")

    section("📡 IO-bound secuencial")
    run_io_tasks()

    section("🧮 CPU-bound secuencial")
    run_cpu_tasks()

    summary([
        ("IO-bound:", f"{run_io_tasks.elapsed:.2f}s"),
        ("CPU-bound:", f"{run_cpu_tasks.elapsed:.2f}s"),
        ("Total:", f"{run_io_tasks.elapsed + run_cpu_tasks.elapsed:.2f}s"),
        ("", ""),
        ("💡", "Todo se ejecutó una cosa después de otra."),
        ("→", "Vamos a 02_async.py"),
    ])


if __name__ == "__main__":
    main()
