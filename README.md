# Compta FR Toolkit

A small, local-first Python toolkit for French accounting students, educators and developers. Its goal is to make common accounting calculations and basic data-quality checks reusable and transparent.

**Status:** 0.1.0 — early educational release. No external runtime dependencies.

## Install

Requires Python 3.9 or later. From the repository directory:

```sh
python -m pip install .
```

## Examples

```python
from compta_fr import depreciation, working_capital, cash_flow

for row in depreciation("130000", 20):
    print(row.year, row.charge, row.closing_net)

print(working_capital(10000, 8000, 12000))  # 6000.00
print(cash_flow(20000, 5000, 8000))       # 17000.00
```

Use integers, decimal strings, or Decimal values rather than binary floating-point numbers. Depreciation uses full years, straight-line calculation and residual value, with rounding adjusted at the end. No prorating, tax depreciation or component treatment is included.

### Basic FEC checks

```sh
python -m compta_fr check-fec examples/sample_fec.txt --pipe
python -m compta_fr depreciation 130000 20
```

Tab-delimited input is the default; use `--pipe` for pipe-delimited files. The checker accepts UTF-8 by default and supports an explicit encoding. It checks a subset of columns, row width, key identifiers, dates, numeric amounts and entry balance grouped by journal and entry number. The example is fabricated and intentionally contains only the six supported fields.

Exit codes: 0 = no detected issues, 1 = structural issues detected, 2 = input or argument error.

**Not a statutory FEC validator.** It does not check all required fields, chronological sequence, file naming, tax rules or alternative montant/sens formats. A clean report does not establish regulatory compliance. Refer to the official [BOFiP format guidance](https://bofip.impots.gouv.fr/bofip/9028-PGP.html/identifiant%3DBOI-CF-IOR-60-40-20-20170607). Never upload real accounting data to public issue reports.

### Financial helpers

- `working_capital`: inventory + operating receivables − operating payables.
- `cash_flow`: operating surplus − increase in operating working capital, a simplified EBE-based proxy excluding tax, interest and other adjustments.
- `margin_rate`: margin divided by revenue, as a percentage.

## Tests

```sh
python -m unittest discover -s tests -v
```

## Roadmap

- Document additional depreciation conventions and add date-aware calculations.
- Expand synthetic FEC fixtures and support for additional export variations.
- Add an optional French-language CLI and additional educational financial indicators.

Contributions are welcome; see [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT. This is an educational project, not professional accounting or tax advice.
