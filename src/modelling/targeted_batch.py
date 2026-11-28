"""Batch 2: a targeted, mostly negative annotation batch for the weak categories.

Why a second batch
------------------
Batch 1 (``suggest_annotation_batch``) mixed uncertainty, rare-category keywords and a random
slice. The four categories that still score worst - CUSTOMER_SUPPORT, TRANSACTION_ISSUES,
OTHER / UNCLEAR and APP_PERFORMANCE - need more labelled examples, and those examples are
found among low-rated reviews, not praise. This batch therefore:

* only draws from reviews rated 1-2 stars (a small, optional fallback to 3 stars when a
  category cannot be filled);
* gives each of the four categories a quota, ranks candidates by a keyword signal plus the
  model's probability for that category, and records which category each review was picked
  for (``target_class``);
* reserves a minimum number of MCo-opCash reviews, because that app has few unlabelled
  reviews and batch 1 contained almost none;
* fills the remaining slots with the reviews the model is least sure about.

What the selection does NOT do
------------------------------
It never decides a label. ``target_class`` and the model's guess are written to a separate
selection log and are NOT shown to annotators, so they cannot anchor the annotator's choice.
Reviews picked this way are not a random sample: use them for training only, never for
validation or test, and do not quote category shares from them.

Leakage guards (same as batch 1)
--------------------------------
The pool excludes labelled reviews, reviews whose text equals a labelled text, and anything
already in an earlier batch.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.config import RANDOM_STATE

CUSTOMER_SUPPORT = "CUSTOMER_SUPPORT"
TRANSACTION_ISSUES = "TRANSACTION_ISSUES"
OTHER_UNCLEAR = "OTHER / UNCLEAR"
APP_PERFORMANCE = "APP_PERFORMANCE"

# 180 targeted + 20 by uncertainty = 200.
DEFAULT_QUOTAS = {CUSTOMER_SUPPORT: 50, TRANSACTION_ISSUES: 50, OTHER_UNCLEAR: 40, APP_PERFORMANCE: 40}
DEFAULT_MIN_PER_APP = {"MCo-opCash": 25}

# Words that help find candidates. They only nominate reviews to read; the annotator decides.
KEYWORDS = {
    CUSTOMER_SUPPORT: (
        r"customer (?:care|service|support|relations)|call ?cent(?:er|re)|help ?(?:line|desk)|"
        r"no one (?:respond|answer|reply)|not (?:respond|answer|reply)|never (?:respond|answer|reply)|"
        r"no (?:response|reply|feedback)|ignor|complain|agent|support|branch|attend|unhelpful|rude"
    ),
    TRANSACTION_ISSUES: (
        r"transaction|transfer|deduct|charged|charges?\b|fees?\b|reversal|revers|refund|pending|"
        r"mpesa|m-pesa|paybill|\bstk\b|withdraw|deposit|send(?:ing)? money|balance|statement|"
        r"timed? ?out|failed|double"
    ),
    APP_PERFORMANCE: (
        r"crash|slow|lag|hang|freez|frozen|loading|error|bug|glitch|stuck|not working|"
        r"does(?:n't| not) (?:work|open)|won't (?:open|load)|keeps? (?:closing|failing|crashing)|"
        r"update|network|server|down\b|opens?\b"
    ),
}
# Reviews about signing in belong to LOGIN_AUTHENTICATION, which is already well covered.
LOGIN_WORDS = (
    r"log ?in|sign ?in|password|\botp\b|\bpin\b|verif|register|registration|biometric|"
    r"fingerprint|face id|activate|activation"
)
# OTHER / UNCLEAR is the vague complaint: negative, short, naming no specific problem.
VAGUE_NEGATIVE = (
    r"\b(?:poor|worst|bad|terrible|useless|disappoint\w*|waste|horrible|rubbish|pathetic|"
    r"nonsense|hate|awful|trash|junk|frustrat\w*|annoying|disgusting)\b"
)
VAGUE_MAX_WORDS = 14

LOGIN_AUTHENTICATION = "LOGIN_AUTHENTICATION"
SERVICE_LIMITATIONS = "SERVICE_LIMITATIONS"
SERVICE_WORDS = (
    r"should add|please add|add (?:a |an |the )?(?:feature|option)|feature|option|limit|cannot|can't|"
    r"can not|unable|not able|no option|missing|lacks?|only allows?|not allow|increase|overdraft|"
    r"loan|statement|international|language|dark mode|not available|unavailable|not supported"
)


def _has(text: pd.Series, pattern: str) -> pd.Series:
    return text.str.contains(pattern, regex=True)


def class_scores(pool: pd.DataFrame, model, text_column: str = "content") -> tuple[pd.DataFrame, pd.Series]:
    """Per-class suitability score (higher = better candidate) and the model's margin."""
    text = pool[text_column].astype(str).str.lower()
    proba = pd.DataFrame(model.predict_proba(pool[text_column]), columns=list(model.classes_), index=pool.index)
    top2 = np.sort(proba.to_numpy(), axis=1)[:, -2:]
    margin = pd.Series(top2[:, 1] - top2[:, 0], index=pool.index)

    def p(label):
        return proba[label] if label in proba.columns else pd.Series(0.0, index=pool.index)

    login = _has(text, LOGIN_WORDS)
    any_specific = login.copy()
    for pattern in KEYWORDS.values():
        any_specific |= _has(text, pattern)

    scores = pd.DataFrame(index=pool.index)
    scores[CUSTOMER_SUPPORT] = _has(text, KEYWORDS[CUSTOMER_SUPPORT]) * 1.0 + 2.0 * p(CUSTOMER_SUPPORT)
    scores[TRANSACTION_ISSUES] = _has(text, KEYWORDS[TRANSACTION_ISSUES]) * 1.0 + 2.0 * p(TRANSACTION_ISSUES)
    # App performance: leave out reviews about signing in (they would just be LOGIN labels).
    app = _has(text, KEYWORDS[APP_PERFORMANCE]) * 1.0 + 2.0 * p(APP_PERFORMANCE)
    scores[APP_PERFORMANCE] = app.where(~login, -np.inf)
    words = text.str.split().str.len()
    vague = _has(text, VAGUE_NEGATIVE) & ~any_specific & (words <= VAGUE_MAX_WORDS)
    scores[OTHER_UNCLEAR] = vague * 1.0 + 2.0 * p(OTHER_UNCLEAR) + (words <= 8) * 0.25
    scores[LOGIN_AUTHENTICATION] = _has(text, LOGIN_WORDS) * 1.0 + 2.0 * p(LOGIN_AUTHENTICATION)
    scores[SERVICE_LIMITATIONS] = _has(text, SERVICE_WORDS) * 1.0 + 2.0 * p(SERVICE_LIMITATIONS)
    return scores, margin


def _tier(score: pd.Series) -> pd.Series:
    """0 = 1-2 stars (preferred), 1 = 3 stars (fallback only), 2 = 4-5 stars (never)."""
    s = pd.to_numeric(score, errors="coerce")
    return pd.Series(np.where(s <= 2, 0, np.where(s <= 3, 1, 2)), index=score.index)


def suggest_targeted_batch(model, pool: pd.DataFrame, size: int = 200, quotas: dict | None = None,
                           min_per_app: dict | None = None, text_column: str = "content",
                           seed: int = RANDOM_STATE) -> pd.DataFrame:
    """Choose ``size`` reviews for the weak categories. Returns the selection log.

    ``quotas`` maps category to number of reviews; slots left over (``size`` minus the
    quotas) go to the least certain negative reviews.
    """
    quotas = dict(DEFAULT_QUOTAS if quotas is None else quotas)
    min_per_app = dict(DEFAULT_MIN_PER_APP if min_per_app is None else min_per_app)
    if sum(quotas.values()) > size:
        raise ValueError("The quotas add up to more than the batch size.")

    pool = pool.reset_index(drop=True)
    rng = np.random.default_rng(seed)
    scores, margin = class_scores(pool, model, text_column)
    # A negligible random term makes ties break the same way every run but not by row order.
    jitter = pd.Series(rng.random(len(pool)) * 1e-6, index=pool.index)
    tier = _tier(pool["score"])
    # 3-star reviews rank far below every 1-2 star review; 4-5 star reviews are never eligible.
    adjusted = scores.add(jitter, axis=0).sub(tier * 100, axis=0)
    adjusted[tier == 2] = -np.inf

    chosen: dict[int, tuple[str, str]] = {}      # row -> (target_class, reason)
    remaining = dict(quotas)

    def best_class(i):
        open_classes = [c for c, n in remaining.items() if n > 0]
        return max(open_classes, key=lambda c: adjusted.at[i, c]) if open_classes else None

    # 1. Reserve reviews from apps that are scarce in the pool (mainly MCo-opCash).
    for app, minimum in min_per_app.items():
        rows = pool.index[(pool["app_name"] == app) & (tier < 2)]
        if not len(rows):
            continue
        ranked = sorted(rows, key=lambda i: max(adjusted.loc[i, c] for c in remaining), reverse=True)
        taken = 0
        for i in ranked:
            if taken >= minimum:
                break
            cls = best_class(i)
            if i in chosen or cls is None or not np.isfinite(adjusted.at[i, cls]):
                continue
            chosen[i] = (cls, f"targeted: {cls} (app balance)")
            remaining[cls] -= 1
            taken += 1
            
    # 2. Fill each category quota, scarcest category first.
    for cls in sorted(quotas, key=lambda c: quotas[c]):
        for i in adjusted[cls].sort_values(ascending=False).index:
            if remaining[cls] <= 0:
                break
            if i in chosen or not np.isfinite(adjusted.at[i, cls]):
                continue
            chosen[i] = (cls, f"targeted: {cls}")
            remaining[cls] -= 1

    # 3. Spend what is left on the least certain negative reviews.
    for i in margin[tier == 0].sort_values().index:
        if len(chosen) >= size:
            break
        if i not in chosen:
            chosen[i] = ("", "uncertainty")

    log = pool.loc[list(chosen)].copy()
    log["target_class"] = [chosen[i][0] for i in log.index]
    log["selection_reason"] = [chosen[i][1] for i in log.index]
    log["class_score"] = [
        scores.at[i, chosen[i][0]] if chosen[i][0] else np.nan for i in log.index
    ]
    log["margin"] = margin.loc[log.index]
    log["is_negative_1_2_stars"] = (tier.loc[log.index] == 0).to_numpy()
    keep = ["reviewId", "app_name", "at", "score", text_column, "target_class", "selection_reason",
            "class_score", "margin", "is_negative_1_2_stars"]
    return log[[c for c in keep if c in log.columns]].reset_index(drop=True)


def annotator_file(log: pd.DataFrame, text_column: str = "content") -> pd.DataFrame:
    """The file annotators receive: review details and empty label columns, nothing the model said."""
    out = log[["reviewId", "app_name", "at", "score", text_column]].copy()
    out["primary_category"] = ""
    out["secondary_category"] = ""
    # Shuffle so annotators do not see all the reviews picked for one category together.
    return out.sample(frac=1, random_state=RANDOM_STATE).reset_index(drop=True)


def summarise(log: pd.DataFrame) -> dict:
    """Quick numbers to check a batch before it goes to annotators."""
    return {
        "reviews": len(log),
        "rated_1_2_stars_share": float(log["is_negative_1_2_stars"].mean()),
        "by_selection": log["selection_reason"].str.replace(r" \(app balance\)", "", regex=True)
                           .value_counts().to_dict(),
        "by_app": log["app_name"].value_counts().to_dict(),
    }