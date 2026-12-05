import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from nbrain_zatca_tlv import (
    ZatcaTLVInvoice,
    ZatcaValidationError,
    decode_zatca_tlv,
    encode_zatca_tlv,
    validate_saudi_vat_number,
)


class TestNBrainZatcaTLV(unittest.TestCase):
    def test_phase1_arabic_roundtrip(self) -> None:
        inv = ZatcaTLVInvoice(
            seller_name="منظومة إن برين للبرمجيات — NBrain",
            vat_registration_number="310122393500003",
            timestamp="2026-12-05T14:30:00Z",
            invoice_total="1150.00",
            vat_total="150",
        )
        encoded = encode_zatca_tlv(inv)
        decoded = decode_zatca_tlv(encoded)
        self.assertEqual(decoded["seller_name"], "منظومة إن برين للبرمجيات — NBrain")
        self.assertEqual(decoded["vat_registration_number"], "310122393500003")
        self.assertEqual(decoded["invoice_total"], "1150.00")
        self.assertEqual(decoded["vat_total"], "150.00")
        self.assertEqual(decoded["phase"], 1)
        self.assertTrue(decoded["valid_saudi_vat"])

    def test_phase2_tags_roundtrip(self) -> None:
        inv = ZatcaTLVInvoice(
            seller_name="NBrain Enterprise Cloud ERP",
            vat_registration_number="300000000000003",
            timestamp="2026-12-05T15:00:00+03:00",
            invoice_total="2300.50",
            vat_total="300.07",
            xml_invoice_hash="Y29tcHV0ZWRfeG1sX2hhc2g=",
            ecdsa_signature=b"\x30\x44\x02\x20sig",
            ecdsa_public_key=b"\x30\x56\x30\x10pub",
            zatca_ca_signature=b"\x30\x45\x02\x21ca",
        )
        encoded = encode_zatca_tlv(inv)
        decoded = decode_zatca_tlv(encoded)
        self.assertEqual(decoded["phase"], 2)
        self.assertEqual(decoded["xml_invoice_hash"], "Y29tcHV0ZWRfeG1sX2hhc2g=")
        self.assertIn("ecdsa_signature", decoded)
        self.assertIn("ecdsa_public_key", decoded)
        self.assertIn("zatca_ca_signature", decoded)

    def test_invalid_vat_rejected(self) -> None:
        self.assertFalse(validate_saudi_vat_number("123456789012345"))
        bad = ZatcaTLVInvoice(
            seller_name="Test",
            vat_registration_number="12345",
            timestamp="2026-12-05T14:30:00Z",
            invoice_total="100.00",
            vat_total="15.00",
        )
        with self.assertRaises(ZatcaValidationError):
            encode_zatca_tlv(bad)

    def test_vat_greater_than_total_rejected(self) -> None:
        bad = ZatcaTLVInvoice(
            seller_name="Test",
            vat_registration_number="310122393500003",
            timestamp="2026-12-05T14:30:00Z",
            invoice_total="100.00",
            vat_total="150.00",
        )
        with self.assertRaises(ZatcaValidationError):
            encode_zatca_tlv(bad)


if __name__ == "__main__":
    unittest.main()
