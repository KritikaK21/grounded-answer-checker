# Grounded Answer Checker

This local Python tool compares an answer with a reference document. It treats each answer sentence as a claim and labels it supported or unsupported using text rules. It uses only the Python standard library.

## Run

With Python 3 installed, open a terminal in this folder and run the three built-in examples.

```text
python checker.py
```

To check your own text, supply both arguments in quotes.

```text
python checker.py --reference "Refunds are processed within 7 days." --answer "Refunds are processed within 14 days."
```

Run the automated tests with the following command.

```text
python -m unittest
```

## Approach

1. Split the reference and answer into sentences. Each answer sentence counts as one claim.
2. Lowercase words and ignore most punctuation. Decimal numbers stay together, and common contractions are expanded.
3. Accept identical normalized word sequences. Otherwise, compare the claim's words with each reference sentence after removing a small list of common words.
4. Require at least 85% of the claim's remaining distinct words to appear in one reference sentence. Reject overlap matches when the sets of numbers or recognized negation words differ.
5. Show the best matching reference sentence and its overlap score. The overall result depends on how many claims are supported.

## Example output

```text
Fully supported
  Supported (100% overlap): Customers can return items within 30 days.
    Closest reference: Customers can return items within 30 days.
  Overall: Fully supported

Unsupported
  Unsupported (80% overlap): Refunds are processed within 14 days.
    Closest reference: Refunds are processed within 7 days.
  Overall: Unsupported

Partially supported
  Supported (100% overlap): Shipping is free.
    Closest reference: Shipping is free.
  Unsupported (100% overlap): Returns are free.
    Closest reference: Returns are not free.
  Overall: Partially supported
```

The last claim has 100% word overlap after common words are removed. The negation check still rejects it.

## Limitations

Text overlap does not establish that a claim follows from the reference. Word order, the scope of negation, and who did what to whom can change meaning without changing the word set. The checker can accept contradictions or reject valid paraphrases.

Policy qualifiers such as `only` and `all` have no special handling. For example, a reference saying only premium members receive free shipping does not support a claim that all members receive it. The built-in overlap threshold rejects that particular claim, but similar wording with more shared words could pass incorrectly.

The checker does not understand units, dates, synonyms, or implied facts. Numbers and negation are compared as sets, which can reject a valid claim when the reference contains extra details. Sentence splitting is basic and may split abbreviations incorrectly. A sentence with several facts is treated as one claim. The overlap score measures shared words and is not a probability of truth.
