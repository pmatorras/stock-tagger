MAX_TAGS = 50
MIN_TAG_LEN = 3
SCENE_RULES = {
    "mountain": ["landscape", "nature", "scenic", "outdoors"],
    "snow":     ["winter", "snowy", "cold"],
    "field":    ["rural", "countryside", "meadow"],
    "house":    ["architecture", "rural", "stone"],
    "tree":     ["forest", "nature"],
}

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



def expand_tags(tags: list[str]) -> list[str]:
    extra = []
    for tag in tags:
        extra += SCENE_RULES.get(tag, [])
    return tags + list(set(extra))
