# Automated tests

Run from the repository root:

```bash
python -m unittest discover -s tests -v
```

The 11 tests use artificial fixtures created in temporary directories, not real complaint records. They verify data quality, denominators, categories, dates and reconciliation.
