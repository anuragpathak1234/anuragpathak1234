"""Rank Markdown revision notes using TF-IDF and cosine similarity."""

import argparse
import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

SAMPLE = Path(__file__).with_name("notes.md")
STOP = set("a an and are by do does for how in is of on the to what which with".split())


@dataclass(frozen=True)
class Note:
    title: str
    line: int
    body: str


def sections(text):
    """Split on level-two headings. Keep the source line for every result."""
    notes = []
    title = ""
    start = 0
    body = []
    for number, line in enumerate(text.splitlines(), start=1):
        if line.startswith("## "):
            if title and body:
                notes.append(Note(title, start, " ".join(body)))
            title = line[3:].strip()
            start = number
            body = []
        elif title and line.strip():
            body.append(line.strip())
    if title and body:
        notes.append(Note(title, start, " ".join(body)))
    return notes


def tokens(text):
    # Split hyphenated words but keep C++ and C# distinct from C.
    terms = re.findall(r"\w+(?:\+\+|#)?", text.casefold())
    return [term for term in terms if term not in STOP]


def vector(terms, idf):
    """Weight each known term, then scale the vector to length one."""
    counts = Counter(terms)
    weights = {t: count * idf[t] for t, count in counts.items() if t in idf}
    length = math.sqrt(sum(w * w for w in weights.values()))
    if length == 0:
        return {}
    return {term: weight / length for term, weight in weights.items()}


class Index:
    def __init__(self, notes):
        notes = list(notes)
        documents = [tokens(note.title + " " + note.body) for note in notes]
        frequency = Counter()
        for terms in documents:
            frequency.update(set(terms))  # Count a word once per section.
        self.idf = {
            term: 1 + math.log((1 + len(documents)) / (1 + count))
            for term, count in frequency.items()
        }
        self.entries = [(note, vector(terms, self.idf))
                        for note, terms in zip(notes, documents)]

    def search(self, query, top=2):
        if top < 1:
            raise ValueError("top must be positive")
        question = vector(tokens(query), self.idf)
        matches = []
        for note, document in self.entries:
            shared = sorted(question.keys() & document.keys())
            if shared:
                # The dot product of unit vectors is their cosine similarity.
                score = sum(question[t] * document[t] for t in shared)
                matches.append((score, note, shared))
        matches.sort(key=lambda result: (-result[0], result[1].line))
        return matches[:top]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", help="A phrase in quotes")
    parser.add_argument("--notes", type=Path, default=SAMPLE)
    parser.add_argument("--top", type=int, default=2)
    args = parser.parse_args()
    try:
        notes = sections(args.notes.read_text(encoding="utf-8-sig"))
        if not notes:
            parser.error("Use a ## heading followed by text for each note")
        results = Index(notes).search(args.query, args.top)
    except (OSError, ValueError) as error:
        parser.error(str(error))

    if not results:
        print("No matching notes. Try a different keyword.")
    for score, note, shared in results:
        print(f"{note.title}  [{args.notes.name}:{note.line}]  score {score:.3f}")
        print(note.body)
        print("Matched words:", ", ".join(shared))


if __name__ == "__main__":
    main()
