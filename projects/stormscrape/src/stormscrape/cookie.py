from dataclasses import dataclass
from typing import Self

from .util import jhash


@dataclass(frozen=True)
class ChallengeCookie:
    code: int

    @classmethod
    def parse(cls, value: str) -> Self:
        code = value.split(",", 1)[0]

        return cls(int(code))

    @property
    def compute(self) -> int:
        return jhash(self.code)
