MAX_TAGS = 50
MIN_TAG_LEN = 3

def clean_tags(tags: list[str], extra: list[str] = []) -> list[str]:
    combined = tags + extra
    cleaned = [
        t.lower().strip()
        for t in combined
        if len(t.strip()) >= MIN_TAG_LEN
    ]
    # Deduplicate preserving order
    seen = set()
    result = []
    for t in cleaned:
        if t not in seen:
            seen.add(t)
            result.append(t)
    return result[:MAX_TAGS]
