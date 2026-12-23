"""A small, local, rule-based grounded answer checker."""

import argparse
import re


NEGATIONS = {"not", "no", "never", "cannot", "without"}
STOP_WORDS = {"a", "an", "the", "is", "are", "was", "were", "of", "in", "on", "to", "and"}
OVERLAP_THRESHOLD = 0.85


def split_sentences(text):
    """Treat each sentence as one claim."""
    return [part.strip() for part in re.split(r'(?<=[.!?])\s+|\n+', text.strip()) if part.strip()]


def words(text):
    """Normalize case and punctuation while keeping decimal numbers."""
    text = text.lower().replace("’", "'")
    text = re.sub(r"\bcan't\b", "cannot", text)
    text = re.sub(r"\bwon't\b", "will not", text)
    text = re.sub(r"\b(\w+)n't\b", r"\1 not", text)
    return re.findall(r"\d+(?:\.\d+)?|[^\W\d_]+", text, flags=re.UNICODE)


def numbers(tokens):
    return {token for token in tokens if token[0].isdigit()}


def match_score(claim, sentence):
    """Return a score and whether this sentence supports the claim."""
    claim_words = words(claim)
    source_words = words(sentence)
    if not claim_words or not source_words:
        return 0.0, False
    if claim_words == source_words:
        return 1.0, True

    meaningful = set(claim_words) - STOP_WORDS
    source = set(source_words) - STOP_WORDS
    if not meaningful:
        return 0.0, False
    score = len(meaningful & source) / len(meaningful)
    # A different number or negation blocks an overlap match.
    if numbers(claim_words) != numbers(source_words):
        return score, False
    if (set(claim_words) & NEGATIONS) != (set(source_words) & NEGATIONS):
        return score, False
    return score, score >= OVERLAP_THRESHOLD


def check_answer(reference, answer):
    """Return one result per claim, including its best matching sentence."""
    sentences = split_sentences(reference)
    results = []
    for claim in split_sentences(answer):
        candidates = [(match_score(claim, sentence), sentence) for sentence in sentences]
        if candidates:
            # Prefer a supporting match, then the highest overlap score.
            (score, supported), sentence = max(candidates, key=lambda item: (item[0][1], item[0][0]))
        else:
            score, supported, sentence = 0.0, False, None
        results.append({"claim": claim, "supported": supported, "score": score, "evidence": sentence})
    return results


EXAMPLES = [
    ("Fully supported", "Customers can return items within 30 days.",
     "Customers can return items within 30 days."),
    ("Unsupported", "Refunds are processed within 7 days.",
     "Refunds are processed within 14 days."),
    ("Partially supported", "Shipping is free. Returns are not free.",
     "Shipping is free. Returns are free."),
]


def display(reference, answer):
    results = check_answer(reference, answer)
    for result in results:
        label = "Supported" if result["supported"] else "Unsupported"
        print(f"  {label} ({result['score']:.0%} overlap): {result['claim']}")
        if result["evidence"]:
            print(f"    Closest reference: {result['evidence']}")
    if not results:
        print("  No claims found.")
    elif all(result["supported"] for result in results):
        print("  Overall: Fully supported")
    elif any(result["supported"] for result in results):
        print("  Overall: Partially supported")
    else:
        print("  Overall: Unsupported")


def main():
    parser = argparse.ArgumentParser(description="Check answer claims against reference text.")
    parser.add_argument("--reference", help="Reference text")
    parser.add_argument("--answer", help="Answer text")
    args = parser.parse_args()
    if (args.reference is None) != (args.answer is None):
        parser.error("provide both --reference and --answer")
    if args.reference is not None:
        display(args.reference, args.answer)
    else:
        for name, reference, answer in EXAMPLES:
            print(name)
            display(reference, answer)
            print()


if __name__ == "__main__":
    main()
