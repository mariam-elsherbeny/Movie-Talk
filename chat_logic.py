"""Works out which movie and which part of it a message is about."""
import re

PARTS = {
    "End": r"\b(ending|finale|at the end|end of|how does .+ end)\b",
    "Beginning": r"\b(at the (start|beginning)|opening|beginning of|how does .+ (start|begin))\b",
    "Middle": r"\b(in the middle|midway|halfway)\b",
}


def natural(title):
    """'Abyss, The' -> 'The Abyss'"""
    return re.sub(r"^(.*), (The|A|An)$", r"\2 \1", title.strip())


def find_movie(text, titles):
    found = []
    for title in titles:
        name = natural(title)
        for form in {name, re.sub(r"^(The|A|An) ", "", name)}:
            # short titles ("Up", "Her") must be typed with the same capitals
            flags = re.IGNORECASE if len(form) >= 5 else 0
            match = re.search(rf"(?<!\w){re.escape(form)}(?!\w)", text, flags)
            if match and (len(form) >= 5 or match.start() > 0 or text.strip() == form):
                found.append((len(form), title, match.group()))
    if not found:
        return None, ""
    _, title, matched = max(found)
    return title, matched


def find_section(text):
    for section, pattern in PARTS.items():
        if re.search(pattern, text, re.IGNORECASE):
            return section
    return "Anywhere"
