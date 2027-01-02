"""Integrasi QRIS Midtrans Core API (tanpa dependensi eksternal tambahan).

Konfigurasi di .streamlit/secrets.toml:
    [midtrans]
    server_key = "SB-Mid-server-..."
    is_production = false
"""
from __future__ import annotations

import base64
import json
import urllib.error
import urllib.request

import streamlit as st


def _cfg() -> dict:
    try:
        return dict(st.secrets.get("midtrans", {}))
    except Exception:
        return {}


def enabled() -> bool:
    key = str(_cfg().get("server_key", "")).strip()
    return bool(key)


def is_production() -> bool:
    return bool(_cfg().get("is_production", False))


def _base_url() -> str:
    return "https://api.midtrans.com" if is_production() else "https://api.sandbox.midtrans.com"


def _auth_header() -> str:
    key = str(_cfg().get("server_key", "")).strip()
    token = base64.b64encode(f"{key}:".encode("utf-8")).decode("ascii")
    return f"Basic {token}"


def _request(method: str, path: str, payload: dict | None = None) -> dict:
    url = _base_url() + path
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={
            "Accept": "application/json",
            "Content-Type": "application/json",
            "Authorization": _auth_header(),
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", errors="ignore")
        try:
            err = json.loads(raw)
            msg = err.get("status_message") or raw
        except Exception:
            msg = raw or str(e)
        raise RuntimeError(f"Midtrans error ({e.code}): {msg}") from e
    except Exception as e:
        raise RuntimeError(f"Gagal terhubung ke Midtrans: {e}") from e


def create_qris(order_id: str, gross_amount: int) -> dict:
    """Buat tagihan QRIS baru melalui Midtrans Core API /v2/charge."""
    payload = {
        "payment_type": "qris",
        "transaction_details": {
            "order_id": str(order_id),
            "gross_amount": int(round(gross_amount)),
        },
        "qris": {"acquirer": "gopay"},
    }
    res = _request("POST", "/v2/charge", payload)
    status_code = str(res.get("status_code", ""))
    if status_code not in ("200", "201"):
        raise RuntimeError(f"Midtrans menolak transaksi: {res.get('status_message', res)}")

    qr_url = ""
    qr_url_v2 = ""
    for act in res.get("actions") or []:
        name = act.get("name")
        if name == "generate-qr-code":
            qr_url = str(act.get("url", ""))
        elif name == "generate-qr-code-v2":
            qr_url_v2 = str(act.get("url", ""))

    return {
        "order_id": res.get("order_id", order_id),
        "transaction_id": res.get("transaction_id", ""),
        "transaction_status": res.get("transaction_status", "pending"),
        "qr_string": str(res.get("qr_string", "")),
        "qr_url": qr_url or qr_url_v2,
        "qr_url_v2": qr_url_v2,
        "expiry_time": str(res.get("expiry_time", "")),
    }


def check_status(order_id: str) -> dict:
    """Cek status transaksi QRIS melalui Midtrans Core API /v2/{order_id}/status."""
    res = _request("GET", f"/v2/{order_id}/status")
    return {
        "order_id": res.get("order_id", order_id),
        "transaction_status": str(res.get("transaction_status", "")),
        "fraud_status": str(res.get("fraud_status", "")),
        "status_message": str(res.get("status_message", "")),
    }


def is_paid(status: dict) -> bool:
    return status.get("transaction_status") in ("settlement", "capture")
