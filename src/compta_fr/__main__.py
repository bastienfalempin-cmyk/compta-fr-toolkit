import argparse
import json
from dataclasses import asdict
from . import check_fec, depreciation

def main():
    parser = argparse.ArgumentParser(description="Local French accounting educational toolkit")
    commands = parser.add_subparsers(dest="command", required=True)
    fec = commands.add_parser("check-fec")
    fec.add_argument("path")
    fec.add_argument("--pipe", action="store_true")
    fec.add_argument("--encoding", default="utf-8-sig")
    dep = commands.add_parser("depreciation")
    dep.add_argument("cost")
    dep.add_argument("years", type=int)
    dep.add_argument("--residual", default="0")
    args = parser.parse_args()
    try:
        if args.command == "check-fec":
            issues = check_fec(args.path, delimiter="|" if args.pipe else "\t", encoding=args.encoding)
            print(json.dumps({"scope": "limited structural checks", "issues": [asdict(i) for i in issues]}, indent=2))
            return int(bool(issues))
        print(json.dumps([asdict(i) for i in depreciation(args.cost, args.years, args.residual)], default=str, indent=2))
        return 0
    except (ValueError, OSError, LookupError) as error:
        parser.exit(2, f"Error: {error}\n")

if __name__ == "__main__":
    raise SystemExit(main())
