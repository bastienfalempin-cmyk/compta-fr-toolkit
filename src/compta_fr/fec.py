"""Limited structural checks for tab/pipe delimited debit-credit FEC exports."""
import csv
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from .finance import decimal

REQUIRED = ("JournalCode", "EcritureNum", "EcritureDate", "CompteNum", "Debit", "Credit")

@dataclass(frozen=True)
class FecIssue:
    line: int
    code: str
    message: str

def check_fec(path, *, delimiter="\t", encoding="utf-8-sig"):
    """Return structural issues; not a legal FEC conformity audit."""
    if delimiter not in ("\t", "|"):
        raise ValueError("Delimiter must be tab or pipe")
    issues = []
    balances = defaultdict(Decimal)
    first_lines = {}
    invalid_entries = set()
    with open(path, encoding=encoding, newline="") as handle:
        reader = csv.reader(handle, delimiter=delimiter, strict=True)
        try:
            headers = next(reader, [])
            missing = set(REQUIRED) - set(headers)
            if missing or len(headers) != len(set(headers)):
                return [FecIssue(1, "header", "Missing or duplicate columns: " + ", ".join(sorted(missing)))]
            count = 0
            for values in reader:
                count += 1
                line = reader.line_num
                if len(values) != len(headers):
                    issues.append(FecIssue(line, "width", "Wrong number of fields"))
                    continue
                row = dict(zip(headers, values))
                key = (row["JournalCode"].strip(), row["EcritureNum"].strip())
                if not all(key) or not row["CompteNum"].strip():
                    issues.append(FecIssue(line, "missing-value", "Missing journal, entry or account identifier"))
                date = row["EcritureDate"]
                try:
                    if len(date) != 8 or not date.isascii() or not date.isdigit():
                        raise ValueError()
                    datetime.strptime(date, "%Y%m%d")
                except ValueError:
                    issues.append(FecIssue(line, "date", "Expected a valid YYYYMMDD date"))
                try:
                    debit, credit = decimal(row["Debit"]), decimal(row["Credit"])
                except ValueError:
                    issues.append(FecIssue(line, "amount", "Invalid debit or credit"))
                    invalid_entries.add(key)
                    continue
                if all(key):
                    balances[key] += debit - credit
                    first_lines.setdefault(key, line)
            if count == 0:
                issues.append(FecIssue(1, "empty", "No accounting entries"))
        except csv.Error as error:
            issues.append(FecIssue(reader.line_num, "csv", str(error)))
    for key, balance in balances.items():
        if key not in invalid_entries and balance:
            issues.append(FecIssue(first_lines[key], "unbalanced", f"Entry {key[0]}/{key[1]} difference: {balance}"))
    return issues
