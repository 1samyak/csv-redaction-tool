# CSV redaction tool

Make a second copy of a CSV with named columns removed or masked. The original is untouched and the command will not overwrite an existing output file.

```sh
python redact.py example.csv redacted.csv --mask contact --drop label
```

The fictional example writes two records:

```csv
id,contact
1,[REDACTED]
2,[REDACTED]
```

Use `--mask` and `--drop` repeatedly for multiple exact header names. The parser rejects missing, empty or duplicate headers and inconsistent row widths. Read/parse errors remove incomplete output, although an abrupt termination may leave a partial file.

**Review before sharing.** Unselected cells, combinations of fields and header names can identify people. This is not automatic anonymization or spreadsheet formula sanitization.

Python 3.10+, standard library. Test with `python -m unittest -v`. MIT.
