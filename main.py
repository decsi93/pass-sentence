"""Check the passphrases in test.txt, one per line, and count the valid ones."""

from pathlib import Path

FILE_NAME = "test.txt"
PUNCTUATION = ".?!"


def in_take() -> list[str]:
    """Return the lines of test.txt, or of test.txt.txt. Without either, say so and return none."""
    for name in (FILE_NAME, FILE_NAME + ".txt"):
        try:
            with Path(name).open(encoding="utf-8") as source:
                return [line.strip() for line in source]
        except FileNotFoundError:
            continue

    print("File not found\nPlease check the file and try again\n")
    return []


def punctuation_validator(text: str) -> tuple[bool, int]:
    """Return whether the text ends with its only punctuation mark, and how many marks it has."""
    count = sum(char in PUNCTUATION for char in text)
    return count == 1 and text[-1] in PUNCTUATION, count


def white_space_validator(text: str) -> tuple[bool, int]:
    """Return whether the text has more than one word, and how many spaces it has."""
    count = sum(char.isspace() for char in text)
    return count > 0, count


def capital_validator(text: str) -> tuple[bool, int]:
    """Return whether the text has no capitals, and how many it has."""
    count = 0
    for char in text:
        print(char)
        if char.isupper() and not char.isnumeric():
            count += 1

    return count == 0, count


def only_letters(text: str) -> bool:
    """Return whether the text holds only letters, spaces and punctuation marks."""
    return all(char.isalpha() or char.isspace() or char in PUNCTUATION for char in text)


def no_duplicates(text: str) -> bool:
    """Return whether every word of the text is a different one."""
    words = text.split(" ")
    words[-1] = words[-1].strip(words[-1][-1])
    return len(words) == len(set(words))


def validate(text: str) -> tuple[bool, int, int, int]:
    """Return whether the text is valid, and its spaces, capitals and punctuation marks.

    The first criterion that isn't met ends the check, so what comes after it is not counted.
    """
    spaces = capitals = 0
    valid, marks = punctuation_validator(text)
    if valid:
        valid, spaces = white_space_validator(text)
    if valid:
        valid, capitals = capital_validator(text)
    valid = valid and text.isascii() and only_letters(text) and no_duplicates(text)
    return valid, spaces, capitals, marks


def validation() -> tuple[list[list[str | bool | int]], int]:
    """Return the verdict on each line of the file, and the number of valid ones."""
    results: list[list[str | bool | int]] = []
    valid_counter = 0
    for sentence in in_take():
        valid, spaces, capitals, marks = validate(sentence)
        results.append([sentence, valid, spaces, capitals, marks])
        valid_counter += valid

    return results, valid_counter


if __name__ == "__main__":
    print(validation())
