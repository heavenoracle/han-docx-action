# Contributing

Changes should preserve deterministic file discovery, local document
processing, and machine-readable reports. Run:

```bash
python -m unittest discover -s tests -v
python -m compileall -q runner.py tests
```

