# nbrain-zatca-tlv — Saudi ZATCA Phase 1 & Phase 2 TLV QR Encoder, Decoder & Validator

Zero-dependency Python library and CLI for **Saudi Arabia ZATCA (Fatoora)** Phase 1 & Phase 2 TLV QR encoding, decoding, and validation with exact `Decimal` financial precision and full Arabic UTF-8 support.

Engineered by **[Eng. Nadeem Mohamed Badr El-Din](https://nadeembadr.com/about/)** & **[NBrain Unified Ecosystem (nbra.in)](https://nbra.in/brand)**.

- Live Saudi ZATCA Cloud ERP Demo: **[zatca.nbra.in](https://zatca.nbra.in)**
- Full ZATCA Phase 2 Architecture Guide: **[nadeembadr.com/solutions/zatca-phase-2-erp/](https://nadeembadr.com/solutions/zatca-phase-2-erp/)**
- LinkedIn Company Page: **[linkedin.com/company/nbrain-studio](https://www.linkedin.com/company/nbrain-studio/)**

---

## Features
- **Zero external dependencies** (pure Python 3.9+ standard library)
- **Full Arabic & English UTF-8 support** for Tag 1 (`seller_name`)
- **Zero-drift `Decimal` quantization** (`ROUND_HALF_UP`) for Tags 4 & 5 (`invoice_total`, `vat_total`)
- **Strict 15-digit Saudi VAT validator** (`^3\d{13}3$`) & ISO-8601 timestamp check
- **Phase 2 Fatoora tags (6–9)**: XML invoice hash, ECDSA signature, ECDSA public key, and ZATCA CA cryptographic stamp
- **Built-in CLI** (`nbrain-zatca-tlv encode` / `nbrain-zatca-tlv decode`)

## Quick Start

```python
from nbrain_zatca_tlv import ZatcaTLVInvoice, encode_zatca_tlv, decode_zatca_tlv

invoice = ZatcaTLVInvoice(
    seller_name="منظومة إن برين — NBrain",
    vat_registration_number="310122393500003",
    timestamp="2026-12-05T14:30:00Z",
    invoice_total="1150.00",
    vat_total="150.00",
)

qr_base64 = encode_zatca_tlv(invoice)
print(qr_base64)
print(decode_zatca_tlv(qr_base64))
```

## CLI Usage

```bash
nbrain-zatca-tlv encode --seller "NBrain ERP" --vat 310122393500003 --timestamp 2026-12-05T14:30:00Z --total 1150.00 --vat-total 150.00
nbrain-zatca-tlv decode "<BASE64_QR_STRING>"
```

## Run Tests

```bash
python -m unittest discover -s tests -v
```

## License
MIT License &copy; 2026 [NBrain Unified Ecosystem (nbra.in)](https://nbra.in) & [Eng. Nadeem Mohamed Badr El-Din](https://nadeembadr.com/about/).
