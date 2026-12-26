"""Checks main.py against the passphrase criteria in the README.

    python3 -m unittest discover -s tests
"""
import contextlib
import importlib.util
import io
import os
import tempfile
import unittest
import warnings
from pathlib import Path

MAIN = Path(__file__).resolve().parent.parent / "main.py"


def validate(*lines: str) -> tuple[list[bool], int]:
    """main.py's verdict on each line of a test.txt with these lines, and its count of valid ones."""
    before = os.getcwd()
    with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
        Path(folder, "test.txt").write_text("\n".join(lines), encoding="utf-8")
        warnings.simplefilter("ignore", ResourceWarning)  # main.py leaves test.txt open
        os.chdir(folder)  # main.py reads test.txt from the current folder, as soon as it is loaded
        try:
            spec = importlib.util.spec_from_file_location("passphrases", MAIN)
            main = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(main)
            results, count = main.validation()
        finally:
            os.chdir(before)
    return [valid for _, valid, *_ in results], count


class Criteria(unittest.TestCase):
    def check(self, line: str, valid: bool):
        self.assertEqual(validate(line), ([valid], int(valid)), line)

    def test_valid(self):
        for line in ("the cat sat.", "is it raining?", "what fun!"):
            self.check(line, True)

    def test_needs_more_than_one_word(self):
        self.check("cat.", False)

    def test_needs_punctuation(self):
        self.check("the cat sat", False)

    def test_only_one_punctuation_mark(self):
        self.check("the cat sat!?", False)

    def test_no_repeated_word(self):
        self.check("the cat saw the dog.", False)
        self.check("dog sees dog.", False)

    def test_no_capitals(self):
        self.check("The cat sat.", False)

    def test_only_english_letters(self):
        self.check("a macska ül.", False)

    def test_each_line_is_judged_alone(self):
        self.assertEqual(validate("The cat sat!?", "the cat sat.", "cat", "what fun!"), ([False, True, False, True], 2))

    def test_punctuation_must_come_last(self):
        self.check("the cat. sat", False)

    def test_no_numbers(self):
        self.check("the 9 cats sat.", False)

    def test_no_other_characters(self):
        self.check("watermelon, pineapple, fig.", False)

    def test_example_from_the_task(self):
        lines = "apple pear!", "plum.", "lemon lime", "pear pear?", "watermelon, pineapple, fig.", "Apple Pear!"
        self.assertEqual(validate(*lines), ([True] + [False] * 5, 1))


if __name__ == "__main__":
    unittest.main()
