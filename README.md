# http_accept_language

Parses `Accept-Language` headers into a list of weighted language ranges.

```python
from http_accept_language import parse

ranges = parse("en-US;q=0.9, fr;q=0.8, *;q=0.1")
for r in ranges:
    print(r.tag, r.quality)
# en-us 0.9
# fr 0.8
# * 0.1
```

## Why this exists

`Accept-Language` looks simple but hides a few traps: q-values can be
out of range, tags can be malformed, and the header can contain empty
entries. A server that wants to pick a language needs a predictable
result. This library makes one decision explicit: malformed entries are
dropped, never guessed at. If a tag or q-value cannot be trusted, it is
removed from the list rather than assigned a default weight. That keeps
the output honest at the cost of losing the occasional recoverable entry.

## Edge cases

Ties are stable: entries with equal q-values keep their original order, so
the server's own ordering survives. A wildcard is returned as the literal
tag `"*"` with its q-value; the caller decides how to interpret it.

## Performance

The window keeps a bounded buffer, so `push` is constant time and memory does not
grow with the length of the stream. `peak` and `trough` are linear in the window
size, which is the trade that keeps `push` cheap.

## Limitations

Values are coerced to floats, so very large integers lose precision. If you need
exact integer aggregates over a window, this is the wrong tool.

