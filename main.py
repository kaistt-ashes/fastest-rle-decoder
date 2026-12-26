"""Fastest run-length decoder.

Input: one line of pairs, a lowercase letter followed by its count
(a3b2c1), in the only file under the input directory.  Output: each
letter written its count of times, plus one newline, in the output
directory under the same name with a .out suffix.  Up to 100,000
pairs decoding to up to 1,000,000 letters; counts have one to seven
digits and neighbouring pairs may share a letter.

No regular expressions: loading that module costs more CPU than the
whole decode.  Two paths, chosen by sampling the head of the line:

* Almost every count is a single digit (the sample holds few digit
  pairs side by side).  The few multi-digit pairs are the only
  places where two digits touch, so a translated mask -- digits
  turned into '0', everything else into a space -- finds them with
  bytes.find in C.  Between them lie long stretches of two-byte
  pairs, decoded without a Python loop: stride slices take the
  letters and the digits apart, translations turn each into an
  index into a table of prebuilt runs, and map() chains add the
  indices and look the runs up.  Each multi-digit pair is expanded
  on its own.  If a misleading sample lets far too many exceptions
  through, this path gives up and the byte loop below redoes it.

* Otherwise, one Python loop over the bytes builds each count digit
  by digit and extends a bytearray with a prebuilt run (counts up
  to 32) or a fresh repetition for larger counts.

Tables are built inside the branch that needs them, so a run never
pays to build the other path's tables.
"""

import os
from operator import add


def _segmented(data, mask_table):
    """Decode when almost all counts are single digits.

    Returns None if there turn out to be too many multi-digit pairs
    for this to pay off, so the caller can fall back.
    """
    letter_index = bytes.maketrans(
        b"abcdefghijklmnopqrstuvwxyz", bytes([i * 9 for i in range(26)])
    )
    digit_index = bytes.maketrans(b"123456789", bytes(range(9)))
    runs = [bytes([97 + letter]) * count
            for letter in range(26) for count in range(1, 10)]
    letter_bytes = [bytes([i]) for i in range(256)]

    mask = data.translate(mask_table)
    find = mask.find
    pieces = []
    extend = pieces.extend
    append = pieces.append
    get_run = runs.__getitem__
    start = 0
    exceptions = 0
    size = len(data)
    pos = find(b"00")
    while pos != -1:
        # pos is the first digit of a multi-digit count; the pair's
        # letter sits just before it, and everything from start to
        # that letter is single-digit pairs.
        letter_pos = pos - 1
        end = pos + 2
        while end < size and 48 <= data[end] <= 57:
            end += 1
        if letter_pos > start:
            stretch = data[start:letter_pos]
            extend(map(get_run, map(add,
                                     stretch[0::2].translate(letter_index),
                                     stretch[1::2].translate(digit_index))))
        append(letter_bytes[data[letter_pos]] * int(data[pos:end]))
        start = end
        exceptions += 1
        if exceptions > 6500:
            return None
        pos = find(b"00", end)
    if size - 1 > start:
        stretch = data[start:-1]
        extend(map(get_run, map(add,
                                 stretch[0::2].translate(letter_index),
                                 stretch[1::2].translate(digit_index))))
    append(b"\n")
    return b"".join(pieces)


def _byte_loop(data):
    """Decode any line with one loop over its bytes."""
    runs = [None] * 97 + [
        [b""] + [bytes([letter]) * count for count in range(1, 33)]
        for letter in range(97, 123)
    ]
    letter_bytes = [bytes([i]) for i in range(256)]
    out = bytearray()
    extend = out.extend
    letter = 0
    count = 0
    for byte in data[:-1]:
        if byte < 58:  # a digit: grow the count
            count = count * 10 + byte - 48
        else:  # a letter: flush the previous run, start a new pair
            if count:
                extend(runs[letter][count] if count < 33
                       else letter_bytes[letter] * count)
            letter = byte
            count = 0
    extend(runs[letter][count] if count < 33
           else letter_bytes[letter] * count)
    extend(b"\n")
    return out


def decode(data):
    if len(data) > 8192:
        # Sample the head: how often do two digits touch, per pair?
        # That is the share of multi-digit counts, and it decides
        # whether the segmented path's per-exception work is repaid
        # by decoding the single-digit stretches in C.
        sample = data[:16384]
        mask_table = bytes.maketrans(
            b"0123456789abcdefghijklmnopqrstuvwxyz\n",
            b"0000000000" + b" " * 27)
        mask = sample.translate(mask_table)
        pairs = len(sample.translate(None, b"0123456789\n"))
        if pairs and mask.count(b"00") * 1000 < pairs * 68:
            result = _segmented(data, mask_table)
            if result is not None:
                return result
    return _byte_loop(data)


def main():
    environ = os.environ
    in_dir = environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = os.listdir(in_dir)[0]
    fd = os.open(in_dir + "/" + name, os.O_RDONLY)
    try:
        # Read exactly the file's size: asking for a megabyte makes
        # the interpreter allocate and clear a megabyte buffer.
        size = os.fstat(fd).st_size
        data = os.read(fd, size)
        while len(data) < size:
            chunk = os.read(fd, size - len(data))
            if not chunk:
                break
            data += chunk
    finally:
        os.close(fd)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    fd = os.open(out_dir + "/" + out_name,
                 os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    try:
        result = decode(data)
        written = os.write(fd, result)
        while written < len(result):
            written += os.write(fd, memoryview(result)[written:])
    finally:
        os.close(fd)


if __name__ == "__main__":
    main()
