import math
import re
import string
from pathlib import Path

WORDLIST_PATH = Path(__file__).with_name("common_passwords.txt")

KEYBOARD_ROWS = ["1234567890", "qwertyuiop", "asdfghjkl", "zxcvbnm"]
LEET_VARIANTS = [
    str.maketrans("@4301$57!", "aeoiossti"),   # 1 -> i
    str.maketrans("@4301$57!", "aeolossti"),   # 1 -> l
]


# ---------------------------------------------------------------- wordlist
def load_common_passwords(path: Path = WORDLIST_PATH) -> dict[str, int]:
    """Load the wordlist as {password: rank}. Line 1 = rank 1 (most common)."""
    ranks: dict[str, int] = {}
    try:
        with open(path, encoding="utf-8", errors="ignore") as f:
            for line in f:
                pw = line.strip().lower()
                if pw and not pw.startswith("#") and pw not in ranks:
                    ranks[pw] = len(ranks) + 1
    except FileNotFoundError:
        print(f"[warning] wordlist not found at {path}; common-password check disabled")
    return ranks


COMMON = load_common_passwords()


# ----------------------------------------------------------------- entropy
def pool_size(text: str) -> int:
    """Size of the character pool an attacker would need to cover for `text`."""
    size = 0
    if any(c.islower() and c.isascii() for c in text):
        size += 26
    if any(c.isupper() and c.isascii() for c in text):
        size += 26
    if any(c.isdigit() for c in text):
        size += 10
    if any(c in string.punctuation for c in text):
        size += len(string.punctuation)
    if any(c == " " for c in text):
        size += 1
    if any(not c.isascii() for c in text):
        size += 64  # rough allowance for accented / non-Latin characters
    return size


def _step(a: str, b: str):
    """Classify the move from char a to char b: repeat, sequence or keyboard walk."""
    a, b = a.lower(), b.lower()
    if a == b:
        return ("rep", 0)
    d = ord(b) - ord(a)
    if abs(d) == 1 and a.isalnum() and b.isalnum():
        return ("seq", d)
    for row in KEYBOARD_ROWS:
        i, j = row.find(a), row.find(b)
        if i != -1 and j != -1 and abs(i - j) == 1:
            return ("kbd", j - i)
    return None


def effective_length(text: str) -> float:
    """Length where repeats ('aaa'), runs ('1234', 'abcd') and keyboard walks
    ('qwerty') count for only a fraction of a character, since they are cheap to guess."""
    if not text:
        return 0.0
    total, prev = 1.0, None
    for a, b in zip(text, text[1:]):
        step = _step(a, b)
        predictable = step is not None and (step[0] == "rep" or step == prev)
        total += 0.2 if predictable else 1.0
        prev = step
    return total


def random_entropy(password: str) -> float:
    pool = pool_size(password)
    if pool == 0:
        return 0.0
    return effective_length(password) * math.log2(pool)


def find_common_match(password: str):
    """Is the password a common one, or a common one with a tacked-on suffix /
    leetspeak ('P@ssw0rd!', 'monkey2024')? Returns (bits, word, note) or None."""
    lowered = password.lower()
    if lowered in COMMON:
        return math.log2(COMMON[lowered] + 1), lowered, "exact"

    m = re.match(r"^(.*?[a-z@4301$57!])([^a-z]*)$", lowered)
    if not m:
        return None
    base, suffix = m.groups()
    suffix_bits = effective_length(suffix) * math.log2(pool_size(suffix)) if suffix else 0

    best = None
    for variant in [base] + [base.translate(t) for t in LEET_VARIANTS]:
        if len(variant) >= 3 and variant in COMMON:
            # +2 bits: attacker also has to try capitalisation / leet tweaks
            bits = math.log2(COMMON[variant] + 1) + suffix_bits + 2
            if best is None or bits < best[0]:
                best = (bits, variant, "variant")
    return best


def calculate_entropy(password: str) -> float:
    """Estimated bits of entropy: pattern-aware, capped by the common-password model."""
    entropy = random_entropy(password)
    match = find_common_match(password)
    if match:
        entropy = min(entropy, match[0])
    return round(entropy, 2)


# ----------------------------------------------------------------- scoring
def score_password(password: str) -> dict:
    """Score out of 100:  entropy 60 + length 20 + character variety 20."""
    length = len(password)
    entropy = calculate_entropy(password)
    match = find_common_match(password)
    feedback = []

    entropy_pts = min(entropy, 80) / 80 * 60
    length_pts = min(length, 16) / 16 * 20
    classes = [
        any(c.islower() for c in password),
        any(c.isupper() for c in password),
        any(c.isdigit() for c in password),
        any(not c.isalnum() for c in password),
    ]
    variety_pts = 5 * sum(classes)
    score = entropy_pts + length_pts + variety_pts

    if length < 8:
        score = min(score, 35)
        feedback.append("Too short: use at least 8 characters (12+ is better).")
    if match:
        if match[2] == "exact":
            score = min(score, 10)
            feedback.append("This is one of the most common passwords.")
        else:
            score = min(score, 30)
            feedback.append(f"Built on a common password ('{match[1]}'); "
                            "tweaks and suffixes don't help.")
    if effective_length(password) < length * 0.75:
        feedback.append("Contains repeats, sequences or keyboard patterns.")
    if not all(classes):
        feedback.append("Mix lowercase, uppercase, digits and symbols.")

    score = round(score)
    if score < 25:
        verdict = "Very Weak"
    elif score < 50:
        verdict = "Weak"
    elif score < 70:
        verdict = "Moderate"
    elif score < 85:
        verdict = "Strong"
    else:
        verdict = "Very Strong"

    return {
        "length": length,
        "entropy": entropy,
        "score": score,
        "verdict": verdict,
        "feedback": feedback,
    }


def main():
    import getpass
    print("🔐 Password Strength Checker 🔐")
    password = getpass.getpass("Enter a password to check (hidden): ")

    result = score_password(password)
    print("\n--- Password Analysis ---")
    print(f"Length:   {result['length']}")
    print(f"Entropy:  {result['entropy']} bits")
    print(f"Score:    {result['score']} / 100")
    print(f"Verdict:  {result['verdict']}")
    for tip in result["feedback"]:
        print(f"  - {tip}")


if __name__ == "__main__":
    main()
