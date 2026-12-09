# Case study: Reliable migration of inconsistent customer files

**Independent technical demonstration | Python · pandas · Pydantic · SQLAlchemy · PostgreSQL**

> This is a portfolio demonstration based on common data-migration requirements, **not a commissioned client engagement**. All published records are synthetic. There are no customer testimonials, production metrics, or performance claims.

## Business problem

Customer information is often supplied as CSV or Excel files with different headers, formatting conventions and incomplete fields. Ad hoc copy-and-paste or one-off scripts can bury errors and make reconciliation difficult.

The goal is to make a controlled migration repeatable: define each source's column mapping, transform to a canonical schema, separate suspect records, and produce evidence of how every batch was handled.

## Architecture

1. Read CSV or XLSX source data.
2. Resolve client-specific source columns using a YAML mapping.
3. Apply controlled defaults and normalize names, dates, phones and email addresses.
4. Validate records against a canonical schema using Pydantic.
5. Separate rejected rows and duplicates detected by normalized email or phone.
6. Export valid, rejected, duplicate and summary outputs.
7. Optionally append accepted records to a PostgreSQL destination.

See [architecture diagram](architecture.md) and [implementation](../src/migration_engine/engine.py).

## Reproducible synthetic example

The committed [four-row source file](../examples/demo_source.csv) contains:

- One accepted record with messy name casing and an uppercase email.
- One rejected record with a missing first name.
- One record with an email that duplicates an earlier accepted record.
- One independent accepted customer record.

Run:

```bash
pip install -e ".[dev]"
python scripts/build_portfolio_demo.py --verify
```

**Observed outcome for the fixed example:**

| Metric | Rows |
| --- | ---: |
| Input rows | 4 |
| Valid records | 2 |
| Rejected records | 1 |
| Duplicate records | 1 |

![Four-row synthetic migration outcome](assets/migration-results.svg)

The reproducibility script runs the actual engine, writes output to `output/portfolio_demo/`, and verifies the committed summary and SVG metadata. Generated CSV reports are not committed because this is a client-shaped data workflow.

## Engineering choices and value

- **Config-driven mapping:** new layouts can usually be handled with YAML instead of another custom processing script.
- **Visible data-quality exceptions:** invalid rows and their reasons are retained for correction.
- **Controlled duplicates:** duplicates are separated for business review instead of silently deleted.
- **Traceable batch summary:** valid + rejected + duplicate counts reconcile to source rows in the supplied demonstration.
- **Optional database load:** accepted records can be appended to PostgreSQL after review.
- **Offline testability:** unit tests and a reproducible demonstration run locally without a live client system or hosted CI.

## Important production boundaries

This version is a **batch-oriented proof of work**, not a production migration service. Duplicate checks compare email and phone **within a single processed batch**. It does not perform fuzzy identity resolution, cross-run deduplication, PostgreSQL upserts, audit-history persistence, rollback management, or enterprise access controls. The PostgreSQL path appends rows and needs a separate idempotency design before repeated production loads.

Before real use, agree on source ownership, PII protection and retention, schema contracts, null-handling policy, migration acceptance criteria, rollback, operational monitoring and source-to-target reconciliation.

## Example consulting deliverable

For an authorized business migration, a focused engagement could include:

1. A short source-profile and field-mapping assessment.
2. One or two approved source adapters and documented canonical schema.
3. Validation/rejection rules signed off by the data owner.
4. A repeatable dry-run and reconciliation report.
5. Tests, documentation and handover.

**Project:** [Client Data Migration Engine](https://github.com/ycailon/client-data-migration-engine)

**Consultant:** [Ysmael Cailon — GitHub portfolio](https://github.com/ycailon)
