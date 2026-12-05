"""Command-line inspector for Saudi ZATCA Phase 1 & Phase 2 TLV QR codes."""

from __future__ import annotations

import argparse
import json
import sys

from . import ZatcaTLVInvoice, decode_zatca_tlv, encode_zatca_tlv


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="nbrain-zatca-tlv",
        description="Saudi ZATCA Phase 1 & Phase 2 TLV QR Encoder/Decoder by NBrain (nbra.in)",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    dec = sub.add_parser("decode", help="Decode a Base64 ZATCA TLV QR string")
    dec.add_argument("payload", help="Base64 TLV string")

    enc = sub.add_parser("encode", help="Encode invoice fields into a Base64 ZATCA TLV QR string")
    enc.add_argument("--seller", required=True, help="Seller legal name (AR or EN)")
    enc.add_argument("--vat", required=True, help="15-digit Saudi VAT number (3xxxxxxxxxxxxx3)")
    enc.add_argument("--timestamp", required=True, help="ISO-8601 timestamp (e.g. 2026-12-05T14:30:00Z)")
    enc.add_argument("--total", required=True, help="Invoice total including VAT")
    enc.add_argument("--vat-total", required=True, help="Total 15%% VAT amount")

    args = parser.parse_args(argv)
    if args.cmd == "decode":
        print(json.dumps(decode_zatca_tlv(args.payload), ensure_ascii=False, indent=2))
        return 0

    inv = ZatcaTLVInvoice(
        seller_name=args.seller,
        vat_registration_number=args.vat,
        timestamp=args.timestamp,
        invoice_total=args.total,
        vat_total=args.vat_total,
    )
    print(encode_zatca_tlv(inv))
    return 0


if __name__ == "__main__":
    sys.exit(main())
