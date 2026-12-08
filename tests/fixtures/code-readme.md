# fastcsv

Reads CSV files about four times faster than the standard library on files over 100 MB.

```python
# These words live in code and must never be flagged: delve, leverage, robust, seamless.
def delve(rows):
    """It's important to note that this is code — not prose."""
    return [r for r in rows]
```

Install it with `pip install fastcsv` and call `fastcsv.read("data.csv")`. The `--robust` flag and the `leverage()` helper are API names, not prose.

See [the benchmark](https://example.com/delve-into-benchmarks?utm_source=newsletter) for numbers.

<!-- unbot-disable-next-line -->
We delve into the parser internals in a separate doc, and this line is suppressed on purpose.

| Option | Default |
|---|---|
| `chunk_size` | 65536 |
