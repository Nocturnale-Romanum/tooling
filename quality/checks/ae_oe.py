import re
import unicodedata
from ..gabc import split_header, words

NAME = 'ae-oe'
DESCRIPTION = ("the diphthongs are written æ and œ, never ae or oe in one syllable; æ is the norm (cælum, not cœlum), "
               "œ only in the stems of OE (cœpi, pœna…), as decided by marteo")

CATEGORIES = [
  ('digraph', 'ae or oe written in two letters inside a syllable'),
  ('oe', 'œ written where the norm is æ'),
  ('ae', 'æ written where the norm is œ'),
]

# Stems written with œ, on lower case letters without accents; the stem is searched anywhere in the word
# (in-obœdientia). The longest stem matching a diphthong wins, so a stem written with æ overrides a shorter
# one written with œ (pænit- over pœn-). Any diphthong matched by no stem is æ.
STEMS = [
  ('cœp', 'cœpi, cœpit, cœpta…'),
  ('pœn', 'pœna, pœnas…'),
  ('pænit', 'pænitentia, pænitet: æ, unlike pœna'),
  ('fœd', 'fœdus, fœda'),
  ('cœn', 'cœna'),
  ('cœt', 'cœtus'),
  ('obœd', 'obœdientia, obœditio'),
  ('fœn', 'fœnum'),
  ('fœcund', 'fœcunda'),
  ('prœl', 'prœlium, prœliari'),
]

DIPHTHONG = re.compile('[æœ]')


def letters(s):
  """Lower case letters of s, without accents nor punctuation; æ, œ and the diaeresis (Noë: hiatus) kept."""
  s = unicodedata.normalize('NFD', s.lower())
  return unicodedata.normalize('NFC', ''.join(c for c in s if c.isalpha() or c == '\u0308'))


def skeleton(s):
  return DIPHTHONG.sub('§', s)


COMPILED = [(stem, label, re.compile('(?=' + re.escape(skeleton(stem)) + ')'), DIPHTHONG.search(stem).start())
            for stem, label in STEMS]


def expected(word, i):
  """(ligature, stem, label) expected for the diphthong at index i of word."""
  best = None
  sk = skeleton(word)
  for stem, label, regex, k in COMPILED:
    for m in regex.finditer(sk):
      if m.start() + k == i and (best is None or len(stem) > len(best[1])):
        best = (stem[k], stem, label)
  return best or ('æ', None, None)


def check(text):
  header, body, off = split_header(text)
  for pos, syls in words(body, off):
    # alternative texts of other strophes, <sp></sp> signs, markup of the other tags
    syls = [re.sub(r'<[^>]*>', '', re.sub(r'\[[^\]]*\]|<sp>.*?</sp>', '', s)) for s in syls]
    parts = [letters(s) for s in syls]
    word = ''.join(parts)
    shown = '-'.join(syls)
    for p in parts:
      for m in re.finditer('ae|oe', p):
        yield pos, f"'{shown}': '{m.group()}' written in two letters in one syllable", 'digraph'
    for m in DIPHTHONG.finditer(word):
      lig, stem, label = expected(word, m.start())
      if m.group() != lig:
        rule = f"stem {stem} ({label})" if stem else 'æ is the norm outside the œ stems'
        yield pos, f"'{shown}': {m.group()} instead of {lig}, {rule}", 'oe' if m.group() == 'œ' else 'ae'
