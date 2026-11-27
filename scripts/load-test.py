#!/usr/bin/env python3
"""Generador de carga controlada de memoria para demostrar el HPA en Kubernetes.

Envía peticiones concurrentes al endpoint opcional /api/v1/debug/stress/memory
sin saturar la CPU ni la RAM de la VM. No requiere dependencias externas.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import sys
import urllib.error
import urllib.request


def send_request(url: str, method: str) -> dict[str, object]:
    """Ejecuta una petición HTTP y decodifica la respuesta JSON."""
    req = urllib.request.Request(url=url, method=method)
    with urllib.request.urlopen(req, timeout=10) as resp:
        raw = resp.read().decode("utf-8")
        return json.loads(raw)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Genera carga controlada de memoria para disparar el HPA."
    )
    parser.add_argument(
        "--base-url",
        default="http://inventory.local",
        help="URL base de la app (por defecto: http://inventory.local)",
    )
    parser.add_argument(
        "--requests",
        type=int,
        default=12,
        help="Cantidad de peticiones a enviar (por defecto: 12)",
    )
    parser.add_argument(
        "--concurrency",
        type=int,
        default=4,
        help="Hilos concurrentes (por defecto: 4)",
    )
    parser.add_argument(
        "--mb",
        type=int,
        default=35,
        help="MiB a reservar por petición (por defecto: 35)",
    )
    parser.add_argument(
        "--seconds",
        type=int,
        default=75,
        help="Segundos antes de liberar la memoria automáticamente (por defecto: 75)",
    )
    parser.add_argument(
        "--clear",
        action="store_true",
        help="Envía DELETE para liberar la memoria sintética en lugar de reservar.",
    )
    args = parser.parse_args()

    base = args.base_url.rstrip("/")
    if args.clear:
        endpoint = f"{base}/api/v1/debug/stress/memory"
        method = "DELETE"
    else:
        endpoint = f"{base}/api/v1/debug/stress/memory?mb={args.mb}&seconds={args.seconds}"
        method = "POST"

    print(f"[INFO] Enviando {args.requests} peticiones ({method}) a {endpoint} ...")
    pods_seen: dict[str, int] = {}
    errors = 0

    with ThreadPoolExecutor(max_workers=args.concurrency) as pool:
        futures = [pool.submit(send_request, endpoint, method) for _ in range(args.requests)]
        for idx, future in enumerate(as_completed(futures), start=1):
            try:
                data = future.result()
                pod = str(data.get("pod", "desconocido"))
                pods_seen[pod] = pods_seen.get(pod, 0) + 1
                print(
                    f"  [{idx:02d}/{args.requests}] pod={pod} "
                    f"total_allocated_mb={data.get('total_allocated_mb')}"
                )
            except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
                errors += 1
                print(f"  [{idx:02d}/{args.requests}] ERROR: {exc}", file=sys.stderr)

    print("\n[RESUMEN] Peticiones atendidas por pod:")
    for pod, count in sorted(pods_seen.items()):
        print(f"  - {pod}: {count} respuestas")
    if errors:
        print(f"[WARN] Hubo {errors} peticiones con error.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
