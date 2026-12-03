import re
import unicodedata
from ..gabc import split_header, words

NAME = 'syllabification'
DESCRIPTION = 'words are cut into syllables according to the rules of RULES (e.g. Pas-cha, not Pa-scha)'

# Syllabification rules. A pattern is written on letters without accents nor punctuation, lower case;
# '-' marks where the syllables must be cut, and no other cut is allowed inside the pattern;
# '^' anchors it at the start of the word, '$' at its end. Only words written in at least two syllables
# are checked (a word in a single group, as in pure text, says nothing about its syllables).
RULES = [
  ('^pas-ch', 'Pascha, Paschæ, paschális…: Pas-cha, not Pa-scha'),
]


def letters(s):
  """Lower case letters of s, without accents nor punctuation; one character per letter of s kept."""
  s = unicodedata.normalize('NFD', s.lower())
  return ''.join(c for c in s if c.isalpha())


def compile_rule(pattern):
  anchor_start, anchor_end = pattern.startswith('^'), pattern.endswith('$')
  core = pattern.strip('^$')
  cuts, plain = set(), ''
  for c in core:
    if c == '-':
      cuts.add(len(plain))
    else:
      plain += c
  regex = re.compile(('^' if anchor_start else '') + '(?=(' + re.escape(plain) + '))' + ('(?=' + re.escape(plain) + '$)' if anchor_end else ''))
  return regex, plain, cuts


COMPILED = [(p, label, *compile_rule(p)) for p, label in RULES]


def check(text):
  header, body, off = split_header(text)
  for pos, syls in words(body, off):
    if len(syls) < 2:
      continue
    parts = [letters(s) for s in syls]
    word = ''.join(parts)
    bounds, n = set(), 0
    for p in parts[:-1]:
      n += len(p)
      bounds.add(n)
    for pattern, label, regex, plain, cuts in COMPILED:
      for m in regex.finditer(word):
        a = m.start()
        inside = {b - a for b in bounds if a < b < a + len(plain)}
        if inside != cuts:
          yield pos, f"'{'-'.join(syls)}' does not follow the rule {pattern} ({label})"
