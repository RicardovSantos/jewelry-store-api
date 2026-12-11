from datetime import datetime, timedelta, timezone
import pytest
from app.models.coupon import Coupon


def _make_coupon(db, **kwargs):
    defaults = dict(
        code="TESTE10",
        discount_type="percent",
        discount_value=10,
        min_order_total=0,
        valid_from=datetime.now(timezone.utc) - timedelta(days=1),
        valid_to=None,
        usage_limit=None,
        times_used=0,
        is_active=True,
    )
    c = Coupon(**{**defaults, **kwargs})
    db.add(c)
    db.commit()
    return c


def _seed_coupon(client, **kwargs):
    from tests.conftest import SessionTest
    db = SessionTest()
    c = _make_coupon(db, **kwargs)
    db.close()
    return c


# ── Cupom válido ─────────────────────────────────────────────────────────────

def test_validate_percent_coupon(client, seed_db):
    _seed_coupon(client, code="DESC10", discount_type="percent", discount_value=10)
    r = client.post("/api/coupons/validate", json={"code": "DESC10", "order_total": 100.0})
    assert r.status_code == 200
    data = r.json()
    assert data["discount"] == pytest.approx(10.0)
    assert data["final_total"] == pytest.approx(90.0)


def test_validate_fixed_coupon(client, seed_db):
    _seed_coupon(client, code="FIXO20", discount_type="fixed", discount_value=20)
    r = client.post("/api/coupons/validate", json={"code": "FIXO20", "order_total": 100.0})
    assert r.status_code == 200
    data = r.json()
    assert data["discount"] == pytest.approx(20.0)
    assert data["final_total"] == pytest.approx(80.0)


def test_validate_primeira10_coupon(client, seed_db):
    _seed_coupon(client, code="PRIMEIRA10", discount_type="percent", discount_value=10)
    r = client.post("/api/coupons/validate", json={"code": "PRIMEIRA10", "order_total": 200.0})
    assert r.status_code == 200
    assert r.json()["discount"] == pytest.approx(20.0)


# ── Rejeições ─────────────────────────────────────────────────────────────────

def test_invalid_code_returns_404(client, seed_db):
    r = client.post("/api/coupons/validate", json={"code": "INEXISTENTE", "order_total": 100.0})
    assert r.status_code == 404


def test_inactive_coupon_returns_422(client, seed_db):
    _seed_coupon(client, code="INATIVO", is_active=False)
    r = client.post("/api/coupons/validate", json={"code": "INATIVO", "order_total": 100.0})
    assert r.status_code == 422


def test_min_order_total_not_met_returns_422(client, seed_db):
    _seed_coupon(client, code="MINIMO", min_order_total=150.0)
    r = client.post("/api/coupons/validate", json={"code": "MINIMO", "order_total": 100.0})
    assert r.status_code == 422


def test_expired_coupon_returns_422(client, seed_db):
    _seed_coupon(client, code="EXPIRADO",
                 valid_from=datetime.now(timezone.utc) - timedelta(days=10),
                 valid_to=datetime.now(timezone.utc) - timedelta(days=1))
    r = client.post("/api/coupons/validate", json={"code": "EXPIRADO", "order_total": 100.0})
    assert r.status_code == 422


def test_usage_limit_exceeded_returns_422(client, seed_db):
    _seed_coupon(client, code="ESGOTADO", usage_limit=5, times_used=5)
    r = client.post("/api/coupons/validate", json={"code": "ESGOTADO", "order_total": 100.0})
    assert r.status_code == 422


def test_percent_discount_capped_at_total(client, seed_db):
    _seed_coupon(client, code="ALTO", discount_type="fixed", discount_value=200)
    r = client.post("/api/coupons/validate", json={"code": "ALTO", "order_total": 50.0})
    assert r.status_code == 200
    data = r.json()
    assert data["final_total"] == pytest.approx(0.0)
    assert data["discount"] == pytest.approx(50.0)
