from decimal import Decimal
from core.igv import calcular_igv_desde_base, calcular_igv_desde_total


def test_desde_base_simple():
    r = calcular_igv_desde_base(Decimal("100"))
    assert r["base"] == Decimal("100.00")
    assert r["igv"] == Decimal("18.00")
    assert r["total"] == Decimal("118.00")


def test_desde_total_caso_sunat():
    # Caso clásico que falla con total*0.18/1.18
    r = calcular_igv_desde_total(Decimal("100"))
    assert r["base"] == Decimal("84.75")
    assert r["igv"] == Decimal("15.25")
    assert r["base"] + r["igv"] == r["total"]  # nunca 100.01


def test_suma_siempre_cuadra():
    for t in ["10", "33.33", "99.99", "123.45", "1000.01"]:
        r = calcular_igv_desde_total(Decimal(t))
        assert r["base"] + r["igv"] == r["total"]


def test_desde_base_redondeo():
    r = calcular_igv_desde_base(Decimal("84.75"))
    assert r["igv"] == Decimal("15.26")  # 84.75*0.18 = 15.255 -> HALF_UP
    assert r["total"] == Decimal("100.01")