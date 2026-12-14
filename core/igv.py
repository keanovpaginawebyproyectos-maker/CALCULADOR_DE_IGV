"""
Lógica de cálculo de IGV (Perú - 18%) siguiendo el criterio SUNAT:
- Base imponible con 2 decimales (ROUND_HALF_UP)
- IGV = Total - Base  (para evitar diferencias de 1 céntimo)
"""
from decimal import Decimal, ROUND_HALF_UP

IGV_RATE = Decimal("0.18")
DOS_DEC = Decimal("0.01")


def _q(valor: Decimal) -> Decimal:
    """Cuantiza a 2 decimales con redondeo HALF_UP (criterio SUNAT)."""
    return valor.quantize(DOS_DEC, rounding=ROUND_HALF_UP)


def calcular_igv_desde_base(base: Decimal) -> dict:
    """Dado un monto BASE (sin IGV), calcula IGV y total."""
    base = _q(Decimal(base))
    igv = _q(base * IGV_RATE)
    total = _q(base + igv)
    return {"base": base, "igv": igv, "total": total}


def calcular_igv_desde_total(total: Decimal) -> dict:
    """
    Dado un monto TOTAL (con IGV incluido), calcula base e IGV.
    Base = total / 1.18  (redondeado a 2 dec)
    IGV  = total - base  (garantiza que base + igv == total)
    """
    total = _q(Decimal(total))
    base = _q(total / (Decimal("1") + IGV_RATE))
    igv = _q(total - base)
    return {"base": base, "igv": igv, "total": total}