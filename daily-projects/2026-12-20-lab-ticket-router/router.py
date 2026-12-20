"""Route a short lab issue with multinomial Naive Bayes, using only Python."""

import argparse
import csv
import math
import re
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVIEW = "review"
FILLER = set("a an the and of on in is to after every keeps won t".split())


def words(message):
    # Treat Wi-Fi, wi fi and WiFi as the same word.
    message = re.sub(r"\bwi[- ]fi\b", "wifi", message.lower())
    tokens = re.findall(r"[a-z0-9]+", message)
    return [token for token in tokens if token not in FILLER]


def read_examples(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        rows = csv.DictReader(file)
        if rows.fieldnames != ["team", "message"]:
            raise ValueError("Expected the header team,message")
        examples = []
        for row in rows:
            team = row["team"].strip()
            message = (row["message"] or "").strip()
            if None in row or not team or team == REVIEW or not words(message):
                raise ValueError(f"Invalid example on line {rows.line_num}")
            examples.append((team, message))
        return examples


class Router:
    def __init__(self, examples):
        self.tickets = Counter()
        self.counts = {}
        self.vocabulary = set()
        for team, message in examples:
            tokens = words(message)
            self.tickets[team] += 1
            self.counts.setdefault(team, Counter()).update(tokens)
            self.vocabulary.update(tokens)
        if not self.vocabulary:
            raise ValueError("Training needs at least one word")

        # Store the denominator for add-one (Laplace) smoothing once per team.
        self.denominator = {
            team: sum(counts.values()) + len(self.vocabulary)
            for team, counts in self.counts.items()
        }

    def predict(self, message):
        known = [word for word in words(message) if word in self.vocabulary]
        if not known:
            return REVIEW

        scores = {}
        total = sum(self.tickets.values())
        for team, counts in self.counts.items():
            # Adding logs avoids multiplying many tiny probabilities.
            score = math.log(self.tickets[team] / total)
            for word in known:
                score += math.log((counts[word] + 1) / self.denominator[team])
            scores[team] = score

        best = max(scores.values())
        winners = [team for team, score in scores.items()
                   if math.isclose(score, best, rel_tol=0, abs_tol=1e-10)]
        return winners[0] if len(winners) == 1 else REVIEW


def evaluate(model, examples):
    # Pick the most frequent training team, breaking ties alphabetically.
    if not examples:
        raise ValueError("Evaluation needs at least one ticket")
    baseline = max(sorted(model.tickets), key=model.tickets.get)
    hits = sum(team == baseline for team, _ in examples)
    print(f"Always choosing {baseline} gets {hits}/{len(examples)} correct")
    correct = reviews = 0
    for actual, message in examples:
        prediction = model.predict(message)
        if prediction == actual:
            correct += 1
        else:
            if prediction == REVIEW:
                reviews += 1
            print(f"{message} -> {prediction} (expected {actual})")
    wrong = len(examples) - correct - reviews
    print(f"{len(examples)} tickets | {correct} correct | {wrong} misrouted | {reviews} for review")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("message", nargs="?", help="Quote a ticket, or omit it to evaluate.")
    parser.add_argument("--train", type=Path, default=HERE / "train.csv")
    parser.add_argument("--test", type=Path, default=HERE / "test.csv")
    args = parser.parse_args()
    try:
        model = Router(read_examples(args.train))
        if args.message is None:
            evaluate(model, read_examples(args.test))
        else:
            print(model.predict(args.message))
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
