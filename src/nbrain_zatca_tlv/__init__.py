"""
nbrain_zatca_tlv — Zero-dependency Saudi ZATCA Phase 1 & Phase 2 TLV QR encoder, decoder, and validator.

Built by Eng. Nadeem Mohamed Badr El-Din (https://nadeembadr.com/about/)
and NBrain Unified Ecosystem (https://nbra.in).
"""

from __future__ import annotations

import base64
import re
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Dict, List, Optional, Union

__all__ = [
    "ZatcaValidationError",
    "ZatcaTLVInvoice",
    "encode_tlv_field",
    "encode_zatca_tlv",
    "decode_zatca_tlv",
    "validate_saudi_vat_number",
    "validate_zatca_invoice",
]

TAG_NAMES: Dict[int, str] = {
    1: "seller_name",
    2: "vat_registration_number",
    3: "timestamp",
    4: "invoice_total",
    5: "vat_total",
    6: "xml_invoice_hash",
    7: "ecdsa_signature",
    8: "ecdsa_public_key",
    9: "zatca_ca_signature",
}

BINARY_TAGS = {7, 8, 9}
SAUDI_VAT_RE = re.compile(r"^3\d{13}3$")


class ZatcaValidationError(ValueError):
    """Raised when an invoice payload violates ZATCA Phase 1/2 TLV constraints."""


@dataclass(frozen=True)
class ZatcaTLVInvoice:
    seller_name: str
    vat_registration_number: str
    timestamp: str
    invoice_total: str
    vat_total: str
    xml_invoice_hash: Optional[str] = None
    ecdsa_signature: Optional[bytes] = None
    ecdsa_public_key: Optional[bytes] = None
    zatca_ca_signature: Optional[bytes] = None

    def to_base64(self, strict: bool = True) -> str:
        return encode_zatca_tlv(self, strict=strict)


def _quantize_money(value: Union[str, int, float, Decimal], field_name: str) -> str:
    try:
        dec = Decimal(str(value).strip())
    except (InvalidOperation, ValueError) as exc:
        raise ZatcaValidationError(f"Invalid decimal value for {field_name}: {value!r}") from exc
    if dec.is_nan() or dec.is_infinite() or dec < Decimal("0"):
        raise ZatcaValidationError(f"{field_name} must be a non-negative finite decimal.")
    return str(dec.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def validate_saudi_vat_number(vat_number: str) -> bool:
    """Validate 15-digit Saudi ZATCA VAT registration number (starts and ends with '3')."""
    return bool(SAUDI_VAT_RE.match(vat_number.strip()))


def validate_iso_timestamp(timestamp: str) -> bool:
    """Validate ISO-8601 timestamp accepted by ZATCA (e.g., 2026-12-05T14:30:00Z)."""
    ts = timestamp.strip()
    if ts.endswith("Z"):
        ts = ts[:-1] + "+00:00"
    try:
        datetime.fromisoformat(ts)
        return True
    except ValueError:
        return False


def encode_tlv_field(tag: int, value: Union[str, bytes]) -> bytes:
    """Encode a single Tag-Length-Value field per ZATCA specification."""
    if not (1 <= tag <= 255):
        raise ZatcaValidationError(f"TLV tag must be between 1 and 255, got {tag}.")
    raw = value.encode("utf-8") if isinstance(value, str) else bytes(value)
    if len(raw) > 255:
        raise ZatcaValidationError(f"TLV tag {tag} payload exceeds 255 bytes ({len(raw)} bytes).")
    return bytes([tag, len(raw)]) + raw


def validate_zatca_invoice(invoice: ZatcaTLVInvoice) -> List[str]:
    """Return a list of validation issues (empty list means fully valid)."""
    errors: List[str] = []
    if not invoice.seller_name or not invoice.seller_name.strip():
        errors.append("Tag 1 (seller_name) must not be empty.")
    if not validate_saudi_vat_number(invoice.vat_registration_number):
        errors.append("Tag 2 (vat_registration_number) must be 15 digits starting and ending with '3'.")
    if not validate_iso_timestamp(invoice.timestamp):
        errors.append("Tag 3 (timestamp) must be a valid ISO-8601 timestamp (e.g., 2026-12-05T14:30:00Z).")
    try:
        inv_total = Decimal(_quantize_money(invoice.invoice_total, "invoice_total"))
        vat_total = Decimal(_quantize_money(invoice.vat_total, "vat_total"))
        if vat_total > inv_total:
            errors.append("Tag 5 (vat_total) cannot exceed Tag 4 (invoice_total).")
    except ZatcaValidationError as exc:
        errors.append(str(exc))
    return errors


def encode_zatca_tlv(invoice: ZatcaTLVInvoice, *, strict: bool = True) -> str:
    """Encode a ZatcaTLVInvoice into a ZATCA-compliant Base64 TLV QR string."""
    if strict:
        issues = validate_zatca_invoice(invoice)
        if issues:
            raise ZatcaValidationError("; ".join(issues))

    inv_total = _quantize_money(invoice.invoice_total, "invoice_total")
    vat_total = _quantize_money(invoice.vat_total, "vat_total")

    chunks = [
        encode_tlv_field(1, invoice.seller_name.strip()),
        encode_tlv_field(2, invoice.vat_registration_number.strip()),
        encode_tlv_field(3, invoice.timestamp.strip()),
        encode_tlv_field(4, inv_total),
        encode_tlv_field(5, vat_total),
    ]
    if invoice.xml_invoice_hash:
        chunks.append(encode_tlv_field(6, invoice.xml_invoice_hash.strip()))
    if invoice.ecdsa_signature:
        chunks.append(encode_tlv_field(7, invoice.ecdsa_signature))
    if invoice.ecdsa_public_key:
        chunks.append(encode_tlv_field(8, invoice.ecdsa_public_key))
    if invoice.zatca_ca_signature:
        chunks.append(encode_tlv_field(9, invoice.zatca_ca_signature))

    return base64.b64encode(b"".join(chunks)).decode("ascii")


def decode_zatca_tlv(b64_payload: str) -> Dict[str, Union[str, int, bool]]:
    """Decode and inspect a Base64 ZATCA TLV QR string into structured fields."""
    try:
        data = base64.b64decode(b64_payload.strip(), validate=True)
    except Exception as exc:
        raise ZatcaValidationError(f"Invalid Base64 TLV payload: {exc}") from exc

    idx = 0
    raw_fields: Dict[int, bytes] = {}
    while idx < len(data):
        if idx + 2 > len(data):
            raise ZatcaValidationError(f"Truncated TLV header at byte offset {idx}.")
        tag = data[idx]
        length = data[idx + 1]
        idx += 2
        if idx + length > len(data):
            raise ZatcaValidationError(f"Truncated TLV value for tag {tag}: expected {length} bytes.")
        raw_fields[tag] = data[idx : idx + length]
        idx += length

    decoded: Dict[str, Union[str, int, bool]] = {}
    for tag, raw in raw_fields.items():
        name = TAG_NAMES.get(tag, f"tag_{tag}")
        if tag in BINARY_TAGS:
            decoded[name] = base64.b64encode(raw).decode("ascii")
        else:
            decoded[name] = raw.decode("utf-8")

    decoded["phase"] = 2 if any(t in raw_fields for t in (6, 7, 8, 9)) else 1
    decoded["valid_saudi_vat"] = validate_saudi_vat_number(str(decoded.get("vat_registration_number", "")))
    return decoded
