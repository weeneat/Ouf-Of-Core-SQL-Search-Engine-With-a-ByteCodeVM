"""Unicode word tokens and Okapi BM25 with Robertson's positive IDF."""
import math
import re

WORDS = re.compile(r"[^\W_]+")


def tokens(text):
    """Yield case-folded alphanumeric runs, treating punctuation as a boundary."""
    for match in WORDS.finditer(text):
        yield match.group().casefold()


def inverse_frequency(documents, frequency):
    return math.log1p((documents - frequency + 0.5) / (frequency + 0.5))


def bm25(tf, length, average, idf):
    """One term's weight with k1=1.2 and b=0.75."""
    return idf * tf * 2.2 / (tf + 1.2 * (0.25 + 0.75 * length / average))
