"""Razorpay payments - TEST MODE ONLY.

Live mode is deliberately impossible: `payments_enabled()` is False unless the
key id starts with "rzp_test_", and every API call checks it again. There is no
setting that turns live mode on.

Only the Python standard library is used (no extra packages). The secret key
never leaves the server; the browser only receives the public key id.
"""
import base64
import hashlib
import hmac
import json
import urllib.error
import urllib.request

from flask import current_app

TEST_KEY_PREFIX = "rzp_test_"


class PaymentError(Exception):
    """A problem talking to Razorpay. The message is safe to show the owner."""


def key_id():
    return current_app.config.get("RAZORPAY_KEY_ID", "")


def _secret():
    return current_app.config.get("RAZORPAY_KEY_SECRET", "")


def payments_enabled():
    """True only with a TEST key id and a secret. A live key disables payments."""
    return key_id().startswith(TEST_KEY_PREFIX) and bool(_secret())


def setup_problem():
    """Plain-language reason why payments are off, or None if they are on."""
    if not key_id() and not _secret():
        return "Razorpay keys are not set. Add the TEST keys to the .env file."
    if key_id().startswith("rzp_live_"):
        return "A LIVE Razorpay key is in the .env file. This website only allows TEST keys, so payments are switched off."
    if not key_id().startswith(TEST_KEY_PREFIX):
        return "The Razorpay key id in the .env file is not a test key (it must start with rzp_test_)."
    if not _secret():
        return "The Razorpay key secret is missing from the .env file."
    return None


def _call(method, path, payload=None):
    if not payments_enabled():
        raise PaymentError(setup_problem() or "Payments are switched off.")
    url = current_app.config["RAZORPAY_API"].rstrip("/") + path
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    token = base64.b64encode(f"{key_id()}:{_secret()}".encode()).decode()
    req.add_header("Authorization", "Basic " + token)
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as err:
        try:
            detail = json.loads(err.read().decode()).get("error", {}).get("description", "")
        except Exception:  # noqa: BLE001 - any unreadable error body
            detail = ""
        current_app.logger.warning("Razorpay API error %s on %s: %s", err.code, path, detail)
        if err.code == 401:
            raise PaymentError("Razorpay did not accept the keys. Check the TEST keys in the .env file.") from None
        raise PaymentError(f"Razorpay could not complete the request. {detail}".strip()) from None
    except (urllib.error.URLError, TimeoutError, OSError):
        current_app.logger.warning("Razorpay not reachable for %s", path)
        raise PaymentError("Could not reach Razorpay. Please check the internet connection and try again.") from None


def create_order(amount_paise, receipt, notes=None):
    """Create a Razorpay order. The amount always comes from our database."""
    return _call("POST", "/orders", {
        "amount": int(amount_paise),
        "currency": "INR",
        "receipt": receipt[:40],
        "notes": notes or {},
    })


def order_payments(order_id):
    """All payment attempts Razorpay has for an order (used by 'Check with Razorpay')."""
    return _call("GET", f"/orders/{order_id}/payments").get("items", [])


def signature_is_valid(order_id, payment_id, signature):
    """Razorpay signs 'order_id|payment_id' with our secret (HMAC-SHA256).
    Only a valid signature proves the payment really happened."""
    if not (order_id and payment_id and signature and _secret()):
        return False
    expected = hmac.new(_secret().encode(), f"{order_id}|{payment_id}".encode(), hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature)
