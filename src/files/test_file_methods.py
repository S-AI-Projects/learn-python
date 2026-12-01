"""Methods of File Objects

@see: https://docs.python.org/3/tutorial/inputoutput.html#methods-of-file-objects

Reading from a file does not always have to be sequential. There are methods to look for
specific locations in the file, much like flipping to a page in a book.
"""


def test_file_methods():
    """Methods of File Objects"""

    multi_line_file = open('src/files/multi_line_file.txt', 'r')
    binary_file = open('src/files/binary_file', 'r')

    # To read a file’s contents, call f.read(size), which reads some quantity of data and returns
    # it as a string (in text mode) or bytes object (in binary mode). size is an optional numeric
    # argument. When size is omitted or negative, the entire contents of the file will be read and
    # returned; it’s your problem if the file is twice as large as your machine’s memory. Otherwise,
    # at most size bytes are read and returned. If the end of the file has been reached, f.read()
    # will return an empty string ('').
    read_data = multi_line_file.read()

    # pylint: disable=duplicate-code
    assert read_data == 'first line\nsecond line\nthird line'

    # To change the file object’s position, use f.seek(offset, from_what). The position is computed
    # from adding offset to a reference point; the reference point is selected by the from_what
    # argument. A from_what value of 0 measures from the beginning of the file, 1 uses the current
    # file position, and 2 uses the end of the file as the reference point. from_what can be omitted
    # and defaults to 0, using the beginning of the file as the reference point.
    assert binary_file.seek(0) == 0  # Go to the 0th byte in the file
    assert binary_file.seek(6) == 6  # Go to the 6th byte in the file

    assert binary_file.read(1) == '6'

    # f.readline() reads a single line from the file; a newline character (\n) is left at the end
    # of the string, and is only omitted on the last line of the file if the file doesn’t end in a
    # newline. This makes the return value unambiguous; if f.readline() returns an empty string,
    # the end of the file has been reached, while a blank line is represented by '\n', a string
    # containing only a single newline.
    multi_line_file.seek(0)

    assert multi_line_file.readline() == 'first line\n'
    assert multi_line_file.readline() == 'second line\n'
    assert multi_line_file.readline() == 'third line'
    assert multi_line_file.readline() == ''

    multi_line_file.close()
    binary_file.close()



def test_file_seek_invariant_for_100_deterministic_cases():
    """Check actual file-method behavior with 100 reproducible inputs."""
    import io
    import random
    from unittest.mock import patch

    text = "first line\nsecond line\nthird line"
    rng = random.Random(54054)
    alphabet = "012345789abcdef"

    cases = ["0123456789abcdef"]
    for _ in range(99):
        prefix = "".join(rng.choice(alphabet) for _ in range(6))
        suffix = "".join(rng.choice(alphabet) for _ in range(9))
        cases.append(prefix + "6" + suffix)

    class RecordingFile(io.StringIO):
        def __init__(self, content):
            super().__init__(content)
            self.events = []

        def seek(self, *args):
            result = super().seek(*args)
            self.events.append(("seek", args, result))
            return result

        def read(self, *args):
            result = super().read(*args)
            self.events.append(("read", args, result))
            return result

    def run_actual_test(content):
        opened = {}

        def fake_open(filename, mode="r"):
            key = str(filename)
            data = text if key.endswith("multi_line_file.txt") else content
            stream = RecordingFile(data)
            opened[key] = stream
            return stream

        with patch("builtins.open", side_effect=fake_open):
            result = test_file_methods()

        assert result is None
        return opened["src/files/binary_file"].events

    expected_trace = [
        ("seek", (0,), 0),
        ("seek", (6,), 6),
        ("read", (1,), "6"),
    ]

    for content in cases:
        assert len(content) == 16
        first = run_actual_test(content)
        second = run_actual_test(content)
        assert first == expected_trace
        assert second == first

        # Neighboring supported offset: seek to byte/character 7.
        neighbor = RecordingFile(content)
        assert neighbor.seek(7) == 7
        assert neighbor.read(1) == content[7]

        repeated = RecordingFile(content)
        assert repeated.seek(7) == 7
        assert repeated.read(1) == content[7]
        assert repeated.events == neighbor.events
