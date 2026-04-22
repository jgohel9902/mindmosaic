"""
Crisis language detection.

This is a conservative keyword-based safety layer. It is NOT a clinical tool;
it exists only to surface supportive resources to users who may be struggling.
"""
from __future__ import annotations

# Word-boundary patterns intentionally broad but not medical terms in isolation.
CRISIS_PHRASES = (
    "kill myself",
    "want to die",
    "end my life",
    "suicide",
    "suicidal",
    "self harm",
    "self-harm",
    "cut myself",
    "no reason to live",
    "can't go on",
    "cant go on",
    "better off dead",
    "hurt myself",
)

# Resources are surfaced to the user but never prescribed - the UI shows them
# as supportive links (verified free, public hotlines).
CRISIS_RESOURCES = [
    {
        "name": "988 Suicide & Crisis Lifeline (US)",
        "contact": "Call or text 988",
        "url": "https://988lifeline.org/",
    },
    {
        "name": "Crisis Text Line (US/UK/CA/IE)",
        "contact": "Text HOME to 741741",
        "url": "https://www.crisistextline.org/",
    },
    {
        "name": "International Association for Suicide Prevention",
        "contact": "Find a helpline in your country",
        "url": "https://www.iasp.info/resources/Crisis_Centres/",
    },
]


def contains_crisis_language(text: str) -> bool:
    """Return True if text contains a phrase suggesting acute distress."""
    if not text:
        return False
    lowered = text.lower()
    return any(phrase in lowered for phrase in CRISIS_PHRASES)
