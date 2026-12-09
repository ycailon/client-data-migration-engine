# Synthetic migration walkthrough: input to exception reports

This example shows **fictional** customer records only. It is a reproducible demonstration, not evidence of a client deployment.

## 1. Source data

The committed [CSV fixture](../examples/demo_source.csv) has source-specific headers and deliberately inconsistent formatting.

| Source row | Customer ID | First Name | Last Name | Email Address | Mobile |
| ---: | --- | --- | --- | --- | --- |
| 2 | CUST-001 | ` juan ` | de la cruz | `JUAN@EXAMPLE.COM` | 09171234567 |
| 3 | CUST-002 | *(empty)* | Santos | maria@example.com | 09181234567 |
| 4 | CUST-003 | John | Duplicate | juan@example.com | 09991234567 |
| 5 | CUST-004 | ` Ana ` | Reyes | `ANA@EXAMPLE.COM` | 09191234567 |

Source-specific headers are mapped to canonical names via [Client A YAML](../config/clients/client_a.yaml).

## 2. Canonical accepted rows

The actual processing pipeline keeps these two records in `valid_records.csv`:

| customer_id | first_name | last_name | email | phone |
| --- | --- | --- | --- | --- |
| CUST-001 | Juan | De La Cruz | juan@example.com | +639171234567 |
| CUST-004 | Ana | Reyes | ana@example.com | +639191234567 |

The engine normalizes case, trims whitespace, and converts supported Philippine mobile formats to E.164-style phone values.

## 3. Rejected record

`rejected_records.csv` contains source row **3** (`CUST-002`) because `first_name` is required and missing. The output retains `_source_row` and `_rejection_reason` so the record can be corrected rather than silently lost.

## 4. Duplicate record

`duplicates.csv` contains `CUST-003`: its normalized email matches the earlier accepted record (`juan@example.com`). The duplicate is excluded from the accepted dataset for **this batch** and retained separately for review.

This is not fuzzy matching or persistent deduplication across imports.

## 5. Reconciliation

![Four-input-row synthetic summary](assets/migration-results.svg)

```text
4 source = 2 valid + 1 rejected + 1 duplicate
```

To reproduce, install the package and run:

```bash
python scripts/build_portfolio_demo.py --verify
```

Then inspect `output/portfolio_demo/{valid_records,rejected_records,duplicates}.csv` and `migration_summary.json`.

For production considerations see the [client-facing case study](case-study.md) and [architecture](architecture.md).
