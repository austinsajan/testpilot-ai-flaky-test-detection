"""A realistic demo suite: some tests are stable, one always fails, and some are
flaky for timing, environment or dependency reasons. Randomness is driven by a
seeded random.Random so a run can be reproduced with --seed."""

from __future__ import annotations

import random
from typing import Callable, Dict


def build_demo_suite(rng: random.Random) -> Dict[str, Callable[[], object]]:
    def test_login_valid_credentials():
        assert "admin".upper() == "ADMIN"

    def test_cart_total_calculation():
        prices = [199.0, 49.5, 0.5]
        assert sum(prices) == 249.0

    def test_discount_code_expired():
        # Genuine bug: the expiry check is inverted, so this fails every time.
        days_left = -1
        is_valid = days_left < 0  # should be days_left >= 0
        assert not is_valid, "Expired discount code was accepted"

    def test_payment_gateway_response():
        # Simulated network latency: sometimes exceeds the 2s timeout.
        latency_s = rng.uniform(0.5, 2.6)
        if latency_s > 2.0:
            raise TimeoutError(f"Payment gateway timed out after {latency_s:.2f}s")

    def test_report_export_locale():
        # Depends on the build agent's locale: some agents use a comma decimal separator.
        agent_locale = rng.choice(["en_IN", "en_IN", "en_IN", "de_DE"])
        formatted = "1,5" if agent_locale == "de_DE" else "1.5"
        assert formatted == "1.5", f"Locale config {agent_locale} changed number format"

    def test_inventory_service_sync():
        # Depends on an external inventory service that is occasionally unavailable.
        if rng.random() < 0.3:
            raise ConnectionError("Inventory service unavailable (connection refused)")

    return {
        "TC-001-login-valid": test_login_valid_credentials,
        "TC-002-cart-total": test_cart_total_calculation,
        "TC-003-discount-expired": test_discount_code_expired,
        "TC-004-payment-gateway": test_payment_gateway_response,
        "TC-005-report-locale": test_report_export_locale,
        "TC-006-inventory-sync": test_inventory_service_sync,
    }
