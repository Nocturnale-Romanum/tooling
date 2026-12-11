import re
from ..gabc import split_header

NAME = 'name-ascii'
DESCRIPTION = ("the name: header is written in plain ASCII so that it can be searched: no accent nor ligature "
               "(caelo, Praecursor, ingreditur), except ë marking a hiatus (Raphaëlis)")

ALLOWED = 'ëË'


def check(text):
  header, body, off = split_header(text)
  for m in re.finditer(r'^name:.*$', header, re.M):
    for i, c in enumerate(m.group()):
      if not (' ' <= c <= '~' or c in ALLOWED):
        yield m.start() + i, f"{c!r} in the name: header {m.group()!r}"
