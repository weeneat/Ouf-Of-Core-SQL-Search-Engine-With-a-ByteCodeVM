# 003 · How does pack_into write page 513?

You already worked out that 513 takes the bytes `01 02` in little-endian order. How does Python know to write two more zero bytes before it moves on to the next field?

`PAGE_HEADER = Struct("<IQHH")` sets the widths in advance. The `<` selects little-endian order. The letters describe four unsigned integers, respectively 4, 8, 2 and 2 bytes wide. The widths add up to 16 bytes. Creating the Struct describes the layout. Calling its method applies that layout to actual values.

```python
page = bytearray(4096)
result = PAGE_HEADER.pack_into(page, 0, 513, 0, 4096, 0)
```

The first argument selects the existing writable buffer. The second sets the starting offset, measured in bytes from the start of that buffer. Think of the remaining arguments as four values lined up underneath the four format letters.

| Format | Value | Destination in page | Bytes written (hex) |
| --- | ---: | --- | --- |
| I | 513 | 0–3 | 01 02 00 00 |
| Q | 0 | 4–11 | 00 00 00 00 00 00 00 00 |
| H | 4096 | 12–13 | 00 10 |
| H | 0 | 14–15 | 00 00 |

Imagine a pencil that starts at offset 0. After writing the page ID, the pencil advances four bytes because the I field is four bytes wide. After the Q field it advances another eight bytes, reaching offset 12. There it encodes the number 4096 in two bytes. The final H consumes two more bytes, ending just before offset 16.

This explains two different numbers in the same call. The second argument, 0, tells Python where to write the header. The fifth argument, 4096, is a number stored inside that header. A later insertion routine will read that number to locate the boundary for record data.

The call overwrites 16 bytes in place. The page still has 4,096 bytes afterward, and the method returns `None`. That is why the constructor returns `page` on the next line. A call to `PAGE_HEADER.pack(513, 0, 4096, 0)` would instead produce a separate 16-byte `bytes` object for the caller to copy into the page.

**Predict a change.** If we changed only the starting offset from 0 to 4, which two page offsets would receive `00 10`?
