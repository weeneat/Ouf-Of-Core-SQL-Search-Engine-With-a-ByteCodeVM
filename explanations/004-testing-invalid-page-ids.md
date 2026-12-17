# 004 · Why does the test pass when empty_page raises an exception?

```python
for invalid in (-1, 2**32):
    with self.assertRaises(ValueError):
        empty_page(invalid)
```

**Line 14 picks the inputs.** An unsigned four-byte page ID can hold integers from 0 through 4,294,967,295. The tuple contains the nearest integer outside each boundary. The loop first assigns −1 to the local variable `invalid`, then assigns 2³² (4,294,967,296) on the next iteration.

**Line 15 sets the expectation for one call.** `self` is the current test instance. Its `assertRaises(ValueError)` method supplies a context manager. The `with` statement lets that manager observe how the indented block ends. Each iteration sets up its own check.

**Line 16 runs the function.** On the first iteration, `empty_page(-1)` fails the lower-bound check and raises `ValueError` before allocating a page. The context manager catches the expected exception, the assertion succeeds, and the loop advances. On the second iteration, the ID equals the excluded upper bound, so the constructor raises the expected exception again.

If either call returns normally, the assertion fails because the expected exception never occurred. If a different exception such as `TypeError` escapes, the test runner reports an error. The existing boundary test passed when run with `python3 -m unittest discover -s tests -k test_page_id_bounds -v`.

**Check your understanding.** If the second input were changed to `2**32 - 1`, what would the constructor do, and what would the test report?
