"""Each check module defines NAME, DESCRIPTION and check(text) -> iterable of (pos, message)."""
from . import ae_oe, asterisk, euouae, name_ascii, ob_cb, repetenda, syllabification

CHECKS = [ob_cb, euouae, repetenda, asterisk, syllabification, ae_oe, name_ascii]
