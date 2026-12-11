import re
from urllib.parse import quote


def jhash(b: int) -> int:
    x = 123456789
    k = 0

    for i in range(1677696):
        x = ((x + b) ^ (x + x % 3 + x % 17 + b) ^ i) % 16776960
        if x % 117 == 0:
            k = (k + 1) % 1111

    return k


def challenge_hash(value: str) -> int:
    code = value.split(",", 1)[0]

    return jhash(int(code))


def fixed_encode_uri_component(value: str) -> str:
    encoded = quote(value, safe="-_.~")
    return re.sub(r"%[0-9A-F]{2}", lambda m: m.group(0).lower(), encoded)
