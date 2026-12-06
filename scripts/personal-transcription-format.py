#!/usr/bin/python3
"""Apply explicit dictation layout commands without rewriting the transcript."""

import re
import sys


NUMBERS = {
    word: index
    for index, word in enumerate(
        ("one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"), 1
    )
}
NUMBER_CUE = re.compile(
    r"(?<!\w)number[ \t]+(" + "|".join(NUMBERS) + r"|10|[1-9])\b[ \t]*[,:]?",
    re.IGNORECASE,
)
PARAGRAPH_CUE = re.compile(
    r"(?<!\w)(?:insert[ \t]+paragraph[ \t]+break|"
    r"new[ \t]+paragraph(?=[ \t]*[.!?:;,]|$))[.!?:;,]?(?!\w)",
    re.IGNORECASE,
)


def format_numbered_lists(text):
    cues = list(NUMBER_CUE.finditer(text))
    # Requiring consecutive 1 and 2 distinguishes a list from prose such as
    # “use plan number one.” Additional items must continue that sequence.
    numbers = [
        NUMBERS.get(cue[1].lower(), int(cue[1]) if cue[1].isdigit() else 0)
        for cue in cues
    ]
    chunks = []
    cursor = 0
    index = 0
    while index + 1 < len(cues):
        if numbers[index:index + 2] != [1, 2] or not text[
            cues[index].end():cues[index + 1].start()
        ].strip():
            index += 1
            continue

        intro = text[cursor:cues[index].start()].rstrip()
        if intro:
            intro = re.sub(r"(?:\s+colon[.,]?|[.,;])$", "", intro, flags=re.IGNORECASE)
            chunks.append(intro + ("\n\n" if intro.endswith((":", "?", "!")) else ":\n\n"))
        number = 1
        while index < len(cues) and numbers[index] == number:
            cue = cues[index]
            if number > 1:
                chunks.append(text[cursor:cue.start()].strip() + "\n")
            chunks.append(f"{number}. ")
            cursor = cue.end()
            index += 1
            number += 1
        while cursor < len(text) and text[cursor] in " \t":
            cursor += 1
    chunks.append(text[cursor:])
    return "".join(chunks)


def format_transcript(text):
    paragraphs = PARAGRAPH_CUE.split(text)
    if len(paragraphs) == 1:
        return format_numbered_lists(text)
    return "\n\n".join(
        format_numbered_lists(paragraph.strip())
        for paragraph in paragraphs
        if paragraph.strip()
    )


if __name__ == "__main__":
    sys.stdout.write(format_transcript(sys.stdin.read()) + "\n")
