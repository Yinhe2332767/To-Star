"""Small text similarity helper for duplicate knowledge-package warnings."""


def brief_similarity(a, b):
    """Best character-match rate when sliding the shorter text over the longer.

    Length gate: if the character counts differ by more than 10% of the longer
    brief, return 0 without sliding.
    """
    a = ''.join(str(a or '').split())
    b = ''.join(str(b or '').split())
    if not a and not b:
        return 1.0
    if not a or not b:
        return 0.0
    longer, shorter = (a, b) if len(a) >= len(b) else (b, a)
    if abs(len(a) - len(b)) > 0.10 * len(longer):
        return 0.0
    best = 0.0
    span = len(longer) - len(shorter) + 1
    for offset in range(span):
        matches = 0
        for i, ch in enumerate(shorter):
            if longer[offset + i] == ch:
                matches += 1
        best = max(best, matches / len(shorter))
        if best >= 1.0:
            break
    return best
