"""Compatibility response helpers for the legacy Mini App envelope."""


def success_response(result: dict) -> dict:
    # The current frontend unwraps the outer result and expects an inner
    # result object. Keep this shape stable while routes are ported.
    return {"ok": True, "result": {"ok": True, **result}}


def error_response(message: str, code: str = "ERROR") -> dict:
    return {"ok": False, "result": {"ok": False, "error": message, "code": code}}
