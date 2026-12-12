#!/usr/bin/env python3

import sys
from collections.abc import Iterator
from typing import IO, Annotated

import backoff
import litellm
import typer
from langcodes import Language
from langdetect import detect
from litellm import ModelResponse
from litellm.exceptions import RateLimitError

app = typer.Typer()

LanguageOption = typer.Option(parser=Language.get)

PROMPT_TEMPLATE = """
You are a professional {source_lang} ({source_code}) to {target_lang} ({target_code}) translator. Your goal is to accurately convey the meaning and nuances of the original {source_lang} text while adhering to {target_lang} grammar, vocabulary, and cultural sensitivities.
Produce only the {target_lang} translation, without any additional explanations or commentary. Please translate the following {source_lang} text into {target_lang}:

{text}
"""


@backoff.on_exception(backoff.constant, Exception, interval=5)
@backoff.on_exception(backoff.expo, RateLimitError)
def completion(model: str, messages: list[dict], **kwargs) -> str:
    generation = litellm.completion(
        model=model,
        messages=messages,
        **kwargs,
    )

    assert isinstance(generation, ModelResponse)
    text = generation.choices[0].message.content
    if not text:
        raise ValueError("Received empty response from model", generation)

    return text


def chunked(lines: IO[str], n: int) -> Iterator[list[str]]:
    count = 0
    chunk: list[str] = []

    for line in lines:
        if line.strip():
            if count == n:
                yield chunk
                chunk, count = [], 0
            count += 1
        chunk.append(line)

    if count:
        yield chunk


@app.command()
def main(
    model: str,
    target: Annotated[Language, LanguageOption],
    source: Annotated[Language | None, LanguageOption] = None,
    template: str = PROMPT_TEMPLATE,
    paragraphs: int = sys.maxsize,
):
    for lines in chunked(sys.stdin, paragraphs):
        text = "".join(lines)
        if not source:
            source = Language.get(detect(text))

        prompt = template.format(
            source_lang=source.display_name(),
            source_code=source.language,
            target_lang=target.display_name(),
            target_code=target.language,
            text=text,
        )

        messages = [
            {"role": "user", "content": prompt},
        ]

        result = completion(model, messages).rstrip("\n")

        print(result)


if __name__ == "__main__":
    app()
