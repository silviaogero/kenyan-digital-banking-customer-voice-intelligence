"""Masking of personal identifiable information in review text and developer replies.

Why this module exists
----------------------
Dropping ``userName`` and ``userImage`` is not enough on its own. Google Play
developer replies usually greet the reviewer by name ("Hi Mwangi, thank you for
your feedback"). In the collected data more than half of all replies contain the
reviewer's first name, so a "working dataset" that only drops the two columns
still identifies reviewers. These helpers close that gap.

All functions are pure and return the input unchanged when it is not a string.
"""

from __future__ import annotations

import re

import pandas as pd

EMAIL_RE = re.compile(r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b")

# Kenyan mobile numbers: 07xx xxx xxx, 01xx xxx xxx, +2547xx xxx xxx, 2547xxxxxxxx,
# with optional spaces, dots or hyphens between the groups.
PHONE_RE = re.compile(r"(?<!\d)(?:\+?254|0)[\s.-]?\d{3}[\s.-]?\d{3}[\s.-]?\d{3}(?!\d)")

# Any other long digit run (account, card, ID or reference numbers).
LONG_NUMBER_RE = re.compile(r"(?<!\d)\d{9,}(?!\d)")

# "Hi John", "Hello Mary Wanjiku", "Dear Peter" at the start of a reply.
GREETING_NAME_RE = re.compile(
    r"^(?P<lead>\W*(?i:hi|hello|dear)\s+)"
    r"(?P<name>[A-Z][A-Za-z'’-]+(?:\s+[A-Z][a-z'’-]+(?=\s*[,!.:\n]))?)"
)
# Words that follow a greeting but are not personal names.
GREETING_ALLOWLIST = {
    "there", "valued", "customer", "customers", "friend", "user", "team", "sir", "madam",
    "all", "everyone", "again", "dear", "client", "esteemed", "kind", "mr", "mrs", "ms",
    "thank", "thanks", "we", "our", "app", "your", "the", "and", "for", "that", "this", "its",
    "equity", "kcb", "coop", "co-op", "bank", "mpesa", "m-pesa", "kindly", "please",
}

NAME_TOKEN_RE = re.compile(r"[A-Za-z][A-Za-z'’-]{2,}")


def mask_contact_details(text):
    """Replace e-mail addresses, phone numbers and long digit strings with tags."""
    if not isinstance(text, str):
        return text
    text = EMAIL_RE.sub("[EMAIL]", text)
    text = PHONE_RE.sub("[PHONE]", text)
    text = LONG_NUMBER_RE.sub("[NUMBER]", text)
    return text


def mask_greeting_name(text):
    """Mask the name in a leading "Hi <name>" / "Hello <name>" / "Dear <name>" greeting."""
    if not isinstance(text, str):
        return text

    match = GREETING_NAME_RE.match(text)
    if not match:
        return text

    first_word = re.split(r"\s+", match.group("name").strip())[0].lower()
    if first_word in GREETING_ALLOWLIST:
        return text
    return match.group("lead") + "[NAME]" + text[match.end():]


def build_common_words(texts: pd.Series, min_count: int = 25) -> frozenset:
    """Lower-case words frequent enough in the corpus that they are not treated as names.

    A reviewer called "Good" or "Bank" must not cause every "good" or "bank" in the
    data to be replaced, because that would damage the text the models learn from.
    """
    from collections import Counter

    counts = Counter(
        w for t in texts.dropna().astype(str) for w in re.findall(r"[a-z']{3,}", t.lower())
    )
    return frozenset(w for w, n in counts.items() if n >= min_count)


def mask_reviewer_name(text, user_name, common_words=frozenset(), require_capitalised=False):
    """Mask tokens of the reviewer's own display name wherever they appear in ``text``.

    ``common_words`` are never masked. With ``require_capitalised`` only occurrences
    written as "Name" or "NAME" are masked, which suits the reviewer's own free text.
    """
    if not isinstance(text, str) or not isinstance(user_name, str):
        return text
    for token in NAME_TOKEN_RE.findall(user_name):
        low = token.lower()
        if low in GREETING_ALLOWLIST or low in common_words:
            continue

        def _replace(match):
            word = match.group(0)
            if require_capitalised and word.islower():
                return word
            return "[NAME]"

        text = re.sub(
            r"(?<![A-Za-z])" + re.escape(token) + r"(?![A-Za-z])",
            _replace,
            text,
            flags=re.IGNORECASE,
        )
    return text


def mask_text(text, user_name=None, *, greeting=False, common_words=frozenset(), require_capitalised=False):
    """Full masking for one string.

    Order: the reviewer's own name, then (for developer replies) the greeting name,
    then e-mail addresses, phone numbers and long digit strings.
    """
    text = mask_reviewer_name(text, user_name, common_words, require_capitalised)
    if greeting:
        text = mask_greeting_name(text)
    return mask_contact_details(text)


def mask_series(
    texts: pd.Series,
    user_names: pd.Series | None = None,
    *,
    greeting: bool = False,
    common_words=frozenset(),
    require_capitalised: bool = False,
) -> pd.Series:
    """Vectorised helper that keeps missing values missing (no NaN -> "" conversion)."""
    names = user_names if user_names is not None else [None] * len(texts)
    return pd.Series(
        [
            mask_text(t, u, greeting=greeting, common_words=common_words, require_capitalised=require_capitalised)
            for t, u in zip(texts, names)
        ],
        index=texts.index,
        name=texts.name,
        dtype=object,
    )


def find_residual_pii(texts: pd.Series) -> dict:
    """Count text rows that still look personal. Used by validation and by the tests."""
    s = texts.dropna().astype(str)
    greeting_hits = 0
    for t in s:
        m = GREETING_NAME_RE.match(t)
        if not m:
            continue
        first_word = re.split(r"\s+", m.group("name").strip())[0].lower()
        if first_word not in GREETING_ALLOWLIST:
            greeting_hits += 1
    return {
        "emails": int(s.str.contains(EMAIL_RE).sum()),
        "phones": int(s.str.contains(PHONE_RE).sum()),
        "long_numbers": int(s.str.contains(LONG_NUMBER_RE).sum()),
        "greeting_names": greeting_hits,
    }
