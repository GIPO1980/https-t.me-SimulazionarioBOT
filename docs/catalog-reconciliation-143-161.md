# Catalog reconciliation: YEAR_ZERO 143 vs master 161

## Verified snapshot on main (2026-11-30)

- `data/equity_master.csv`: 161 unique ticker rows.
- `data/equity_year_zero.json`: 143 unique observations, `quotes_ok=143`, `quotes_pending=0`.
- All 143 YEAR_ZERO tickers exist in the master.
- The master contains exactly 18 additional tickers not included in the YEAR_ZERO observation set: 17 `PREMIUM` instruments and one `USA` instrument (BABA).
- `data/equity_price_history.jsonl`: 1,024 existing records, 143 distinct tickers, including the original baseline and later snapshots/5-minute observations. This file is append-only.

## The 18 additional master instruments

| Ticker | Company | Exchange | ISIN | Group |
|---|---|---|---|---|
| ADS.DE | adidas AG | XETRA | DE000A1EWWW0 | PREMIUM |
| AIR.PA | Airbus SE | Euronext Paris | NL0000235190 | PREMIUM |
| ALV.DE | Allianz SE | XETRA | DE0008404005 | PREMIUM |
| ASML.AS | ASML Holding N.V. | Euronext Amsterdam | NL0010273215 | PREMIUM |
| BABA | Alibaba Group Holding Ltd ADR | NYSE | US01609W1027 | USA |
| BAYN.DE | Bayer AG | XETRA | DE000BAY0017 | PREMIUM |
| BNP.PA | BNP Paribas SA | Euronext Paris | FR0000131104 | PREMIUM |
| CBK.DE | Commerzbank AG | XETRA | DE000CBK1001 | PREMIUM |
| EL.PA | EssilorLuxottica SE | Euronext Paris | FR0000121667 | PREMIUM |
| ENR.DE | Siemens Energy AG | XETRA | DE000ENER6Y0 | PREMIUM |
| IFX.DE | Infineon Technologies | XETRA | DE0006231004 | PREMIUM |
| IVG.MI | Iveco Group N.V. | Borsa Italiana | NL0015000LU4 | PREMIUM |
| MC.PA | LVMH | Euronext Paris | FR0000121014 | PREMIUM |
| OR.PA | L'Oréal S.A. | Euronext Paris | FR0000120321 | PREMIUM |
| RHM.DE | Rheinmetall AG | XETRA | DE0007030009 | PREMIUM |
| RWE.DE | RWE AG | XETRA | DE0007037129 | PREMIUM |
| SAP.DE | SAP SE | XETRA | DE0007164600 | PREMIUM |
| VOW3.DE | Volkswagen AG | XETRA | DE0007664039 | PREMIUM |

## Permanent retention rules

1. **Do not delete or rewrite any acquired price/history record to force the count from 161 to 143.**
2. YEAR_ZERO is the 143-instrument reference cohort, not a destructive whitelist for the master.
3. The 18 additions remain in `equity_master.csv` as retained supplemental instruments. They can be separately enabled/qualified later without changing the historical baseline.
4. Any future ticker/ISIN/futures-contract change creates a new dated identity/version or successor link. The prior identifier and observations remain archived.
5. Corrections are append-only and auditable: record source, timestamp, old value, corrected value and reason. Never silently overwrite historical evidence.
6. Commodity certificate ISIN, underlying ISIN and expiring futures contract are separate identities. A roll to a new contract must append a new contract mapping and validity interval; it must not erase the old mapping.

## Scope of this reconciliation

This is a documentation and test-contract change only. It intentionally does not delete, reorder, renumber or edit the 161 master rows, the 143 YEAR_ZERO observations, the 1,024 history records, or any premium/KID audit record.
