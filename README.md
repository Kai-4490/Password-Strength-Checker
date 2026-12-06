Password Strength Checker

A command-line password strength checker written in Python. It goes beyond simple "has a number and a symbol" rules: it estimates entropy in a pattern-aware way, checks the password against a list of the most common passwords, and gives a score out of 100 with feedback on how to improve.

Built as a beginner-friendly cybersecurity scripting project. No external dependencies.

Features
Pattern-aware entropy: repeats (aaaa), sequences (1234, abcd) and keyboard walks (qwerty) count for only a fraction of a character, since they are cheap to guess.
Common-password detection: checks against a wordlist of ~250 of the most common passwords, including variants such as P@ssw0rd! (leetspeak) and monkey2024 (common word plus suffix).
Score out of 100: 60 points for entropy, 20 for length, 20 for character variety, with caps for short or common passwords.
Verdicts: Very Weak, Weak, Moderate, Strong, Very Strong.
Actionable feedback: tells you what's wrong with the password.
Hidden input: the password isn't echoed to the screen (uses getpass).
Swappable wordlist: drop in any one-password-per-line list, such as one from SecLists.
Requirements
Python 3.9 or newer
No third-party packages
Usage
Keep main.py and common_passwords.txt in the same folder.
Run:
bash
python main.py

(Use python3 main.py on macOS/Linux if python doesn't work.)

Type a password when prompted. Nothing appears on screen as you type; press Enter when done.
Example output
🔐 Password Strength Checker 🔐
Enter a password to check (hidden):

--- Password Analysis ---
Length:   9
Entropy:  14.78 bits
Score:    30 / 100
Verdict:  Weak
  - Built on a common password ('password'); tweaks and suffixes don't help.

PyCharm note: the built-in Run console doesn't support getpass. Enable Emulate terminal in output console in your run configuration, or run the script from PyCharm's Terminal tab.

How it works
Entropy

Entropy estimates how many bits of guessing work an attacker needs.

Pool size: the number of possible characters implied by the password (26 lowercase, 26 uppercase, 10 digits, 32 punctuation, 1 space, plus an allowance for non-ASCII characters).
Effective length: the password length, but repeated characters, sequences and keyboard walks count as 0.2 each.
Formula: effective_length × log2(pool_size).
Common-password cap: if the password (or a leetspeak/suffix variant) is in the wordlist, entropy is capped at roughly log2(rank) plus the cost of the suffix, because an attacker would try it early.
Scoring
Component	Max points	Notes
Entropy	60	Scales up to 80 bits
Length	20	Scales up to 16 characters
Variety	20	5 points each for lowercase, uppercase, digits, symbols

Caps: under 8 characters caps the score at 35; an exact common password caps it at 10; a variant of a common password caps it at 30.

Score	Verdict
0-24	Very Weak
25-49	Weak
50-69	Moderate
70-84	Strong
85-100	Very Strong
Using a bigger wordlist

Replace common_passwords.txt with any list in the same format: one password per line, most common first (line number is used as the rank). Lines starting with # are ignored.

Project structure
.
├── main.py                # the checker
├── common_passwords.txt   # common-password wordlist (line order = rank)
└── README.md
Limitations
A common word that isn't in the wordlist gets no penalty, so a leetspeak word like Tr0ub4dor&3 can still score high. A larger wordlist reduces this.
Repeated chunks (abab, abcabc) aren't detected.
Entropy is an estimate, not a guarantee. It does not know whether a password has appeared in a real data breach.
The password never leaves your machine; this tool makes no network requests.
Ideas for improvement
Check passwords against breach data via the Have I Been Pwned range API (k-anonymity, so the full password is never sent).
Detect repeated chunks and dates.
Add a GUI (for example with CustomTkinter) or a --file mode for batch checking.
Add unit tests.
Disclaimer

This is an educational project. Use a reputable password manager and unique passwords for real accounts, and don't rely on any single tool's rating.
