"""
02 — Ejecución Asíncrona con asyncio
=====================================
Demo progresiva:
  1. await una por una        → sin mejora
  2. asyncio.gather() con IO  → ⚡ mejora notable
  3. asyncio.gather() con CPU → 🐢 sin mejora

¿Por qué? asyncio corre en UN SOLO THREAD.
"""

import asyncio
from utils import (
    header,
    section,
    summary,
    timed_async,
    simular_io_async,
    simular_cpu_async,
)


@timed_async("IO secuencial (6 tareas)")
async def io_secuencial():
    await simular_io_async(1)
    await simular_io_async(2)
    await simular_io_async(3)
    await simular_io_async(4)
    await simular_io_async(5)
    await simular_io_async(6)


@timed_async("IO con gather (6 tareas)")
async def io_con_gather():
    await asyncio.gather(
        simular_io_async(1),
        simular_io_async(2),
        simular_io_async(3),
        simular_io_async(4),
        simular_io_async(5),
        simular_io_async(6),
    )


@timed_async("CPU con gather (6 tareas)")
async def cpu_con_gather():
    await asyncio.gather(
        simular_cpu_async(1),
        simular_cpu_async(2),
        simular_cpu_async(3),
        simular_cpu_async(4),
        simular_cpu_async(5),
        simular_cpu_async(6),
    )


async def main():
    header("EJECUCIÓN ASÍNCRONA (asyncio)")

    section("DEMO 1: await secuencial (una por una)")
    await io_secuencial()
    print("💡 Sin mejora — cada await espera al anterior")

    section("DEMO 2: asyncio.gather() — IO concurrente")
    await io_con_gather()
    print("⚡ ¡Todas corrieron al mismo tiempo!")
    print("   Mientras una esperaba, el event loop ejecutó otra.")

    section("DEMO 3: asyncio.gather() — CPU (¿mejora?)")
    await cpu_con_gather()
    print("🐢 Sin mejora — simular_cpu() NUNCA hace await")
    print("   asyncio corre en UN SOLO THREAD → no hay paralelismo.")

    summary([
        ("IO secuencial:", f"{io_secuencial.elapsed:.2f}s"),
        ("IO con gather:", f"{io_con_gather.elapsed:.2f}s  ← ⚡ concurrencia!"),
        ("CPU con gather:", f"{cpu_con_gather.elapsed:.2f}s  ← 🐢 sin mejora"),
        ("", ""),
        ("💡", "asyncio resuelve IO-bound, pero NO CPU-bound."),
        ("→", "Para CPU necesitamos threads → 03_threads.py"),
    ])


if __name__ == "__main__":
    asyncio.run(main())
