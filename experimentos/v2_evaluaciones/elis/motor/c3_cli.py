"""CLI del incremento C3 de máscaras y soft gating independiente L/R."""
import argparse
import sys

import consenso_inv3


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", help="manifiesto JSON y raíz de las referencias")
    parser.add_argument("output_dir", help="directorio de salida que aún no exista")
    args = parser.parse_args(argv)
    try:
        report = consenso_inv3.render_consensus(args.manifest, args.output_dir)
    except (ValueError, OSError, consenso_inv3._IntegrityError) as exc:
        print(f"C3: {exc}", file=sys.stderr)
        return 1
    print(report["status"])
    return 0 if report["status"] == "OUTPUTS_WRITTEN" else 2


if __name__ == "__main__":
    raise SystemExit(main())
