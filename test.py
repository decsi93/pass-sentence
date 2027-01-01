"""An earlier version of the punctuation check in main.py, with an example."""


def punctuation_validator(text: str) -> bool:
    """Return whether the text has exactly one punctuation mark."""
    return sum(char in ".?!" for char in text) == 1


a = punctuation_validator("hi!")
print(a)
