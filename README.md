<div align="center">

# 🔐 Password Strength Checker

A Python command-line tool that rates your password with pattern-aware entropy and common-password detection.

![Python](https://img.shields.io/badge/python-3.9%2B-blue) ![Dependencies](https://img.shields.io/badge/dependencies-none-brightgreen)

</div>

## ✨ Features

- 📊 **Pattern-aware entropy:** repeats (`aaaa`), sequences (`1234`) and keyboard walks (`qwerty`) count for less
- 🚫 **Common-password check:** catches `password`, `P@ssw0rd!` and `monkey2024` against a ~250-entry wordlist
- 🎯 **Score out of 100** with a verdict from *Very Weak* to *Very Strong*
- 💡 **Feedback** on how to improve
- 🙈 **Hidden input** and no network requests

## 🚀 Usage

Keep `main.py` and `common_passwords.txt` in the same folder, then run:

```bash
python main.py
```

```
🔐 Password Strength Checker 🔐
Enter a password to check (hidden):

--- Password Analysis ---
Length:   9
Entropy:  14.78 bits
Score:    30 / 100
Verdict:  Weak
  - Built on a common password ('password'); tweaks and suffixes don't help.
```

## 🧮 How it's scored

| Part | Points |
|---|---|
| Entropy | 60 |
| Length | 20 |
| Character variety | 20 |

Short or common passwords are capped at a low score no matter what else they contain.

## 📝 Notes

- To use a bigger wordlist, replace `common_passwords.txt` (one password per line, most common first).
- Entropy is an estimate and doesn't know about real data breaches.
- Educational project: use a password manager for real accounts.
