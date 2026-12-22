import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

API_BASE_URL = os.getenv("DRAX_API_URL", "http://localhost:8080").rstrip("/")
USE_API = os.getenv("DRAX_USE_API", "false").lower() in ("1", "true", "yes")


def api_disponible(timeout: float = 1.5) -> bool:
    if not USE_API:
        return False
    try:
        with urlopen(f"{API_BASE_URL}/api/creditos/resumen", timeout=timeout) as resp:
            return 200 <= resp.status < 300
    except (URLError, TimeoutError, OSError):
        return False


def request_json(method: str, path: str, payload: dict | None = None, timeout: float = 5.0):
    url = f"{API_BASE_URL}{path}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {"Accept": "application/json"}
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = Request(url, data=data, headers=headers, method=method.upper())
    try:
        with urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8")
            return json.loads(body) if body else None
    except HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code} en {method.upper()} {path}: {detail}") from exc

def deshacer_ultimo_pago(credito_id: int):
    return request_json("DELETE", f"/api/creditos/{credito_id}/pagos/ultimo")

def listar_cuentas_fijas(propiedad: str | None = None):
    params = {"propiedad": propiedad} if propiedad else None
    return request_json("GET", "/api/cuentas-fijas", params=params)

def crear_cuenta_fija(payload: dict):
    return request_json("POST", "/api/cuentas-fijas", json=payload)

def actualizar_cuenta_fija(cuenta_id: int, payload: dict):
    return request_json("PUT", f"/api/cuentas-fijas/{cuenta_id}", json=payload)

def eliminar_cuenta_fija(cuenta_id: int):
    return request_json("DELETE", f"/api/cuentas-fijas/{cuenta_id}")

def listar_ingresos(mes: str | None = None, titular: str | None = None):
    params = {}
    if mes:
        params["mes"] = mes
    if titular:
        params["titular"] = titular
    return request_json("GET", "/api/ingresos", params=params or None)

def crear_ingreso(payload: dict):
    return request_json("POST", "/api/ingresos", json=payload)

def actualizar_ingreso(ingreso_id: int, payload: dict):
    return request_json("PUT", f"/api/ingresos/{ingreso_id}", json=payload)

def eliminar_ingreso(ingreso_id: int):
    return request_json("DELETE", f"/api/ingresos/{ingreso_id}")