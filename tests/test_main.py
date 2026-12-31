"""Checks main.py against the passphrase criteria in the README.

python3 -m unittest discover -s tests
"""

import ast
import contextlib
import io
import runpy
import tempfile
import unittest
from pathlib import Path

MAIN = Path(__file__).resolve().parent.parent / "main.py"


def run(*lines: str, name: str = "test.txt") -> str:
    """What main.py prints in a folder that holds a file with these lines."""
    output = io.StringIO()
    with tempfile.TemporaryDirectory() as folder, contextlib.chdir(folder), contextlib.redirect_stdout(output):
        Path(name).write_text("\n".join(lines), encoding="utf-8")
        runpy.run_path(str(MAIN), run_name="__main__")
    return output.getvalue()


def results(*lines: str) -> tuple[list[tuple[str, bool, int, int, int]], int]:
    """The last line of the output: each line with its verdict and counters, and the count of valid ones."""
    verdicts, count = ast.literal_eval(run(*lines).splitlines()[-1])
    return [tuple(verdict) for verdict in verdicts], count


def validate(*lines: str) -> tuple[list[bool], int]:
    """main.py's verdict on each line, and its count of valid ones."""
    verdicts, count = results(*lines)
    return [valid for _, valid, *_ in verdicts], count


class Criteria(unittest.TestCase):
    def check(self, line: str, *, valid: bool) -> None:
        self.assertEqual(validate(line), ([valid], int(valid)), line)

    def test_valid(self) -> None:
        for line in ("the cat sat.", "is it raining?", "what fun!"):
            self.check(line, valid=True)

    def test_needs_more_than_one_word(self) -> None:
        self.check("cat.", valid=False)

    def test_needs_punctuation(self) -> None:
        self.check("the cat sat", valid=False)

    def test_only_one_punctuation_mark(self) -> None:
        self.check("the cat sat!?", valid=False)

    def test_no_repeated_word(self) -> None:
        self.check("the cat saw the dog.", valid=False)
        self.check("dog sees dog.", valid=False)

    def test_no_capitals(self) -> None:
        self.check("The cat sat.", valid=False)

    def test_only_english_letters(self) -> None:
        self.check("a macska ül.", valid=False)

    def test_each_line_is_judged_alone(self) -> None:
        self.assertEqual(validate("The cat sat!?", "the cat sat.", "cat", "what fun!"), ([False, True, False, True], 2))

    def test_punctuation_must_come_last(self) -> None:
        self.check("the cat. sat", valid=False)

    def test_no_numbers(self) -> None:
        self.check("the 9 cats sat.", valid=False)

    def test_no_other_characters(self) -> None:
        self.check("watermelon, pineapple, fig.", valid=False)

    def test_example_from_the_task(self) -> None:
        lines = "apple pear!", "plum.", "lemon lime", "pear pear?", "watermelon, pineapple, fig.", "Apple Pear!"
        self.assertEqual(validate(*lines), ([True] + [False] * 5, 1))


class Output(unittest.TestCase):
    def test_counts_spaces_capitals_and_punctuation(self) -> None:
        self.assertEqual(results("The Cat sat."), ([("The Cat sat.", False, 2, 2, 1)], 0))

    def test_stops_counting_at_the_first_failure(self) -> None:
        self.assertEqual(results("The Cat sat!?"), ([("The Cat sat!?", False, 0, 0, 2)], 0))

    def test_the_file_may_end_in_txt_txt(self) -> None:
        self.assertIn("['what fun!', True, 1, 0, 1]", run("what fun!", name="test.txt.txt"))

    def test_importing_it_prints_nothing(self) -> None:
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            runpy.run_path(str(MAIN), run_name="main")
        self.assertEqual(output.getvalue(), "")

    def test_without_a_file_it_says_so(self) -> None:
        output = run("what fun!", name="other.txt")
        self.assertEqual(output, "File not found\nPlease check the file and try again\n\n([], 0)\n")


if __name__ == "__main__":
    unittest.main()
