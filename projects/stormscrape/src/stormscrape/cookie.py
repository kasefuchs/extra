from dataclasses import dataclass
from typing import Self

from .util import jhash


@dataclass(frozen=True)
class ChallengeCookie:
    code: int
    age: int
    sec: bool

    @classmethod
    def parse(cls, value: str) -> Self:
        code, age, sec, *_ = value.split(",")

        return cls(int(code), int(age), int(sec) != 0)

    @property
    def computed(self) -> int:
        return jhash(self.code)
