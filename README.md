# Out-of-core SQL and full-text search engine

A Python database project for querying a collection of logs or documents larger than its in-memory page cache. The planned engine will compile SQL into bytecode for a register-based virtual machine. The storage layer persists variable-length records in 4 KiB pages on Linux.

## Try a page

Use Python 3.10 or newer. The project uses the standard library. Run this example from the repository root.

```sh
python3 - <<'PY'
from pydb_vm.io_layer.page import empty_page, insert_record, read_page_header, read_record

page = empty_page(513)
slot = insert_record(page, b"cat")
print(slot)
print(read_record(page, slot))
print(read_page_header(page))
PY
```

Expected output

```text
0
b'cat'
PageHeader(page_id=513, lsn=0, record_start=4093, slot_count=1)
```

The three bytes of `cat` occupy offsets 4093 through 4095. Slot 0 lives at offsets 16 through 19 and stores the record's starting offset and length. A second insert appends another slot and places its payload immediately before `cat`.

## Page layout

| Region | Contents |
| --- | --- |
| First 16 bytes | Little-endian page ID, log sequence number, start of record data, and slot count |
| Slot directory | Four bytes per record, growing forward from offset 16 |
| Free space | Bytes between the end of the directory and the start of record data |
| Record data | Variable-length payloads, growing backward from the end of the page |

An empty page fits one payload of up to 4,076 bytes. Every insert checks that both the payload and its slot fit before writing. A zero-length payload uses one slot.

## Insert and scan a file

The CLI accepts one hexadecimal record per line. An empty line stores an empty record. From the repository root with a fresh database, these commands append two records to a file and read them back in another process.

```sh
printf '636174\n00ff0a\n' | python3 -m pydb_vm insert records.db
python3 -m pydb_vm scan records.db
```

The scan prints `636174` and `00ff0a` on separate lines. Repeat inserts append records to the file.

## Run the tests

```sh
python3 -m unittest discover -s tests -v
```

The suite checks the binary layout, invalid headers, successive inserts, exact fits, and byte-for-byte preservation after a rejected insert.

## Roadmap

Upcoming stages add a buffer pool, write-ahead logging, B+ tree indexes, BM25 text ranking, and SQL execution on the bytecode VM.

The design describes the planned stages and their acceptance checks. The progress ledger tracks implemented milestones and measured performance. [Design](DESIGN.md) · [Progress and benchmarks](PROGRESS.md)
