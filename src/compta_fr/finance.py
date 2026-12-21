"""Explicit, decimal-based accounting calculations (amounts in euros)."""
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation

def decimal(value):
    """Convert decimal text, integer or Decimal; reject floats and non-finite values."""
    if isinstance(value, (bool, float)):
        raise ValueError("Use decimal text, integers or Decimal, not floating point")
    try:
        result = Decimal(str(value).strip().replace(",", "."))
    except InvalidOperation as error:
        raise ValueError("Invalid decimal amount") from error
    if not result.is_finite():
        raise ValueError("Amount must be finite")
    return result

def money(value):
    return decimal(value).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

@dataclass(frozen=True)
class DepreciationYear:
    year: int
    opening_net: Decimal
    charge: Decimal
    closing_net: Decimal

def depreciation(cost, years: int, residual=0):
    """Straight-line schedule for full annual periods; prorating is not included."""
    cost, residual = money(cost), money(residual)
    if type(years) is not int or years <= 0 or cost < 0 or not 0 <= residual <= cost:
        raise ValueError("Expected positive integer years and 0 <= residual <= cost")
    base = cost - residual
    annual = money(base / years)
    net = cost
    schedule = []
    for year in range(1, years + 1):
        charge = net - residual if year == years else min(annual, net - residual)
        schedule.append(DepreciationYear(year, net, charge, net - charge))
        net -= charge
    return tuple(schedule)

def working_capital(inventory, receivables, payables):
    """Simplified operating working capital requirement (BFR)."""
    return money(decimal(inventory) + decimal(receivables) - decimal(payables))

def cash_flow(operating_surplus, opening_bfr, closing_bfr):
    """Simplified EBE less change in operating BFR; excludes tax and interest."""
    return money(decimal(operating_surplus) - (decimal(closing_bfr) - decimal(opening_bfr)))

def margin_rate(margin, revenue):
    """Margin as a percentage of revenue (taux de marge sur chiffre d'affaires)."""
    revenue = decimal(revenue)
    if revenue <= 0:
        raise ValueError("Revenue must be positive")
    return money(decimal(margin) / revenue * 100)
