"""Educational French accounting and data-quality tools."""
from .finance import depreciation, working_capital, cash_flow, margin_rate
from .fec import check_fec, FecIssue

__version__ = "0.1.0"
__all__ = ["depreciation", "working_capital", "cash_flow", "margin_rate", "check_fec", "FecIssue"]
