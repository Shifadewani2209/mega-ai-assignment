import re


def estimate_tokens(text: str) -> int:
    return max(1, int(len(re.findall(r"\w+|[^\w\s]", text)) * 1.25))

