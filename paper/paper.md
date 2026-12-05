---
title: 'nbrain-zatca-tlv: A Zero-Dependency Decimal-Safe Python Engine for Saudi ZATCA Phase 1 and Phase 2 TLV QR Validation'
tags:
  - Python
  - e-invoicing
  - ZATCA
  - TLV
  - financial software
authors:
  - name: Nadeem Mohamed Badr El-Din
    orcid: 0009-0005-5836-2631
    corresponding: true
    affiliation: "1, 2"
affiliations:
  - name: NBrain Unified Ecosystem (nbra.in), Cairo, Egypt
    index: 1
  - name: Helwan International Technological University (HITU), Cairo, Egypt
    index: 2
date: 06 December 2026
bibliography: paper.bib
---

# Summary

`nbrain-zatca-tlv` is a zero-dependency Python 3.10+ library and CLI implementing deterministic Tag-Length-Value (TLV) Base64 QR encoding, decoding, 15-digit Saudi VAT number validation, and exact `Decimal` (`ROUND_HALF_UP`) VAT arithmetic compliant with the Saudi Zakat, Tax and Customs Authority (ZATCA) Fatoora Phase 1 (Tags 1–5) and Phase 2 (Tags 1–9) e-invoicing specifications [@Badr2026ZatcaMCP].

# Statement of Need

Enterprise Resource Planning (ERP) teams integrating with ZATCA across Saudi Arabia and MENA regularly encounter two silent production defects: (1) computing TLV length headers using Unicode character counts instead of UTF-8 byte lengths for Arabic seller names (truncating every subsequent tag), and (2) calculating 15% VAT totals with IEEE-754 binary floating-point numbers, producing 1-halala rounding discrepancies rejected by ZATCA Fatoora validation. Official ZATCA tooling requires heavy JVM or .NET runtimes; `nbrain-zatca-tlv` delivers a pure standard-library engine validated against an open 50-case CC-BY-4.0 synthetic benchmark dataset (`zatca-tlv-benchmark`) and exposed to AI agents via the Official MCP Registry (`nbrain-zatca-mcp`).

# Architecture and Evaluation

All string fields are encoded strictly in UTF-8 prior to measuring single-byte TLV lengths (`<= 255` bytes), Phase 2 cryptographic payloads (Tags 6–9: XML SHA-256 hash, ECDSA signature, public key, CSID stamp) are decoded as raw hexadecimal byte streams without UTF-8 corruption, and all monetary operations use `decimal.Decimal` quantized to `0.01` SAR with `ROUND_HALF_UP`.

# References
