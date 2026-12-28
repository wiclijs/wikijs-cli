####################################################################################################
#
# wikijs-cli - A CLI for Wiki.js
# Copyright (C) 2025 Fabrice SALVAIRE
# SPDX-License-Identifier: GPL-3.0-or-later
#
####################################################################################################

__all__ = ['TokenType', 'Token', 'Tokenizer', 'starts_with']

####################################################################################################

import re
import unicodedata
from dataclasses import dataclass
from enum import Enum
from typing import Final

####################################################################################################

class TokenType(Enum):
    WORD = "word"
    SPACE = "space"

####################################################################################################

@dataclass  # (frozen=True)
class Token:
    text: str
    type: TokenType
    span: tuple[int, int]  # (start, end), end excluded
    index: int
    typed_index: int = None  # ty: ignore[invalid-assignment]

    ##############################################

    @property
    def is_space(self) -> bool:
        return self.type == TokenType.SPACE

    @property
    def is_word(self) -> bool:
        return self.type == TokenType.WORD

    ##############################################

    def __str__(self) -> str:
        # {self.span}
        return f"Token {self.type} @{self.typed_index}/{self.index} '{self.text}'"

####################################################################################################

class Tokenizer:
    """Split a string into words and runs of spaces."""

    _PATTERN = re.compile(r"(?P<word>[^ ]+)|(?P<space> +)")

    ##############################################

    def __init__(self, text: str):
        self.text: Final[str] = text
        self.tokens: Final[list[Token]] = [
            Token(m.group(), TokenType(m.lastgroup), m.span(), i)
            for i, m in enumerate(self._PATTERN.finditer(text))
        ]
        word_index = 0
        space_index = 0
        for token in self.tokens:
            match token.type:
                case TokenType.WORD:
                    token.typed_index = word_index
                    word_index += 1
                case TokenType.SPACE:
                    token.typed_index = space_index
                    space_index += 1

    ##############################################

    @property
    def number_of_words(self) -> int:
        """Return the number of word tokens."""
        return sum(p.type is TokenType.WORD for p in self.tokens)

    @property
    def number_of_spaces(self) -> int:
        """Return the number of space tokens."""
        return sum(p.type is TokenType.SPACE for p in self.tokens)

    ##############################################

    def token_at(self, position: int) -> Token | None:
        """Return the token containing the position, or None if outside the string."""
        # Fixme: use bisect() ?
        if position == len(self.text):
            return self.tokens[-1]
        return next(
            (p for p in self.tokens if p.span[0] <= position < p.span[1]),
            None,
        )

####################################################################################################

def _normalize(text: str) -> str:
    """Return text with case and accents removed, for comparison only."""
    # casefold() is a stronger lower(): it also maps "ß" to "ss"
    decomposed = unicodedata.normalize("NFD", text.casefold())
    # NFD splits "é" into "e" + a combining accent, which we then drop
    return "".join(c for c in decomposed if not unicodedata.combining(c))


def starts_with(text: str, prefix: str) -> bool:
    """Case- and accent-insensitive version of str.startswith()."""
    return _normalize(text).startswith(_normalize(prefix))
