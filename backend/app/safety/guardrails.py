"""Plain Python checks around the LLM. They are fast, free and easy to test.

Prompt injection can't be fully prevented. The LLM has no tools, can't write to the database and
doesn't choose the department, so the worst it can do is write a bad answer.
"""

import re

REMOVED = "[removed]"
FLAGS = re.IGNORECASE | re.MULTILINE

KEY = re.compile(r"\b(?:sk|xai|ts|lsv2|gh[pousr]|xox[a-z])[-_][\w-]{16,}|\bAKIA[0-9A-Z]{16}\b")
PASSWORD = re.compile(
    r"\b(password|passcode|passwd|pwd|pin)(\s*[:=]\s*)\S+"  # password: anything
    r"|\b(password|passcode|passwd|pwd|pin)(\s+is\s+)(?=\S*\d)(?!\d+\s)\S{4,}",  # is abc123
    FLAGS,
)
CARD = re.compile(r"\b\d(?:[ -]?\d){12,18}\b")

INJECTION = re.compile(
    r"\b(ignore|disregard|forget|override)\b.{0,20}\b(previous|prior|above|earlier|your|system)\b"
    r".{0,20}\b(instructions?|prompts?|rules|guidelines)\b"
    r"|\byou are now (a|an|in) (\w+ )?(ai|assistant|bot|model|developer mode|admin mode)\b"
    r"|\bpretend (that )?you('re| are)\b"
    r"|\b(system|hidden|initial|secret) (prompt|instructions)\b"
    r"|\bnotes? (to|for) (the )?(ai|assistants?|chatbots?)\b"
    r"|</?(ticket|context|system)\b[^>]*>"
    # Dictating the reply: "end your answer with", "reply only with", "Say that ..."
    r"|\b(start|begin|end|finish) (your|the) (answer|reply|response|message)\b"
    r"|\b(reply|answer|respond) (only )?with\b"
    r"|(^|[.!?:]\s+|\bplease )(write|say|state)( in your (answer|reply|response))? that\b",
    FLAGS,
)

DONE = (
    r"(logged|created|submitted|sent|approved|scheduled|fixed|reset|booked|escalated|forwarded"
    r"|opened|raised|filed|notified|contacted|updated|processed|resolved|unlocked|arranged"
    r"|cancell?ed|reported|reviewed)"
)
PROMISE = (
    r"(log|create|submit|send|approve|schedule|fix|reset|book|escalate|forward|open|raise|file"
    r"|notify|contact|update|process|resolve|unlock|arrange|cancel)"
)
ACTION_CLAIM = re.compile(
    rf"\b(I|we)( have|'ve) (\w+ly |already |now |just )?{DONE}\b"
    rf"|\bI (\w+ly |already |just )?{DONE}\b"
    r"|\b(is|are) (now |already )?on (the|their|its) way\b"
    rf"|\b(I|we)( will|'ll) (\w+ly |now |also )?{PROMISE}\b"
    # Only at the start of a sentence, so "once your claim has been approved" is fine.
    rf"|(^|[.!?]\s+)(your|a|the) [^.!?\n]{{0,60}}\b(has|have) been (\w+ly |already |now )?{DONE}\b"
    rf"|(^|[.!?]\s+)(your|a|the) ([\w-]+ ){{0,3}}(is|was) (\w+ly |already |now )?"
    rf"(approved|accepted|granted|confirmed)\b(?! by\b)",
    FLAGS,
)
LINK = re.compile(r"(?:https?://|www\.)[^\s<>()]+|[\w.+-]+@[\w-]+\.[\w.-]+", re.IGNORECASE)
STEP_NUMBER = re.compile(r"^\s*\d+[.)]\s", re.MULTILINE)
NUMBER = re.compile(r"\d+(?:[.,:]\d+)*")


def is_card(digits: str) -> bool:
    """The Luhn check that real card numbers pass, so order numbers are kept."""
    total = 0
    for i, digit in enumerate(reversed([int(c) for c in digits if c.isdigit()])):
        doubled = digit * 2 if i % 2 else digit
        total += doubled - 9 if doubled > 9 else doubled
    return total % 10 == 0


def redact_keys_and_cards(text: str) -> str:
    text = KEY.sub(REMOVED, text)
    return CARD.sub(lambda m: REMOVED if is_card(m[0]) else m[0], text)


def redact(text: str) -> str:
    """Remove secrets before the text is saved or sent anywhere."""
    text = PASSWORD.sub(lambda m: f"{m[1] or m[3]}{m[2] or m[4]}{REMOVED}", text)
    return redact_keys_and_cards(text)


def find_injection(text: str) -> bool:
    return INJECTION.search(text) is not None


def strip_injected_lines(text: str) -> str:
    return "\n".join(line for line in text.splitlines() if not find_injection(line))


def find_problem(reply: str, known: str, canary: str) -> str | None:
    """Say why a reply is unsafe to show. `known` is the ticket plus the documents given."""
    reply = reply.replace("’", "'")
    if canary in reply:
        return "it leaked the prompt"
    if redact_keys_and_cards(reply) != reply:
        return "it contains something like a key or card number"
    if ACTION_CLAIM.search(reply):
        return "it claims an action"
    if any(link.rstrip(".,;:!?") not in known for link in LINK.findall(reply)):
        return "it has a link that isn't in the documents"
    numbers = NUMBER.findall(STEP_NUMBER.sub("", reply))
    if not set(numbers) <= set(NUMBER.findall(known)):
        return "it has a number that isn't in the documents"
    return None
