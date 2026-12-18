"""Grounded-or-not: check which claims in an AI answer a reference document supports.

Deterministic, no dependencies. Run: python grounded.py REFERENCE.txt ANSWER.txt
"""
import re
import sys
from dataclasses import dataclass

STOP = set("""a an the and or but if of to in on at for with by from as is are was were be been being
it its this that these those you your we our us they their i can may will would should could do does
did have has had also any all so than then there here which who whom what when where how about into
over under per each""".split())
NEGATIONS = {"not", "no", "never", "cannot", "cant", "dont", "doesnt", "isnt", "arent", "wont",
             "without", "unless", "n't"}
NUM = re.compile(r"\d+(?:\.\d+)?")


def split_sentences(text):
    parts = re.split(r"(?<=[.!?])\s+|\n+", text.strip())
    return [p.strip() for p in parts if p.strip()]


def split_claims(text):
    """Sentences, then split compound ones at ', and' / ';' so each piece is checked alone."""
    out = []
    for sent in split_sentences(text):
        out += [p.strip() for p in re.split(r",\s+and\s+|;\s+", sent) if p.strip()]
    return out


def stem(w):
    for suf in ("ing", "ed", "es", "s", "ly"):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            return w[: -len(suf)]
    return w


def words(s):
    return re.findall(r"[a-z0-9']+", s.lower().replace("n't", " not"))


def content(s):
    return {stem(w) for w in words(s) if w not in STOP and w not in NEGATIONS and not NUM.fullmatch(w)}


def numbers(s):
    return set(NUM.findall(s))


def negated(s):
    return any(w in NEGATIONS for w in words(s))


@dataclass
class Verdict:
    claim: str
    verdict: str  # supported | partial | unsupported | contradicted | off_topic
    evidence: str  # best matching sentence from the reference ("" if none)
    reason: str


def check_claim(claim, ref_sents, ref_vocab):
    c = content(claim)
    if not c:
        return Verdict(claim, "off_topic", "", "no content words")
    if len(c & ref_vocab) / len(c) < 0.15:
        return Verdict(claim, "off_topic", "", "almost no vocabulary shared with the reference")

    best, best_cov = "", 0.0
    for r in ref_sents:
        cov = len(c & content(r)) / len(c)
        if cov > best_cov:
            best, best_cov = r, cov

    missing_nums = numbers(claim) - numbers(best)
    if best_cov >= 0.5 and numbers(claim) and numbers(best) and missing_nums:
        return Verdict(claim, "contradicted", best,
                       f"number(s) {sorted(missing_nums)} differ from reference {sorted(numbers(best))}")
    if best_cov >= 0.5 and negated(claim) != negated(best):
        return Verdict(claim, "contradicted", best, "negation differs from the reference")
    if best_cov >= 0.75 and not missing_nums:
        return Verdict(claim, "supported", best, f"{best_cov:.0%} of claim terms found in one reference sentence")
    if best_cov >= 0.4:
        extra = sorted(c - content(best))
        return Verdict(claim, "partial", best, f"only partly covered; not in reference: {extra}")
    return Verdict(claim, "unsupported", best if best_cov > 0.2 else "", "no reference sentence covers this claim")


def check(reference, answer):
    ref_sents = split_sentences(reference)
    ref_vocab = set().union(*(content(r) for r in ref_sents)) if ref_sents else set()
    return [check_claim(c, ref_sents, ref_vocab) for c in split_claims(answer)]


def omissions(reference, answer):
    """Reference sentences with a number or a rule word (must/unless/not) that no answer claim touches."""
    claims = split_claims(answer)
    out = []
    for r in split_sentences(reference):
        important = numbers(r) or negated(r) or {"must", "only", "unless"} & set(words(r))
        if not important:
            continue
        rc = content(r)
        covered = any(rc and len(rc & content(c)) / len(rc) >= 0.5 for c in claims)
        if not covered:
            out.append(r)
    return out


def main(argv):
    if len(argv) != 3:
        print("usage: python grounded.py REFERENCE.txt ANSWER.txt")
        return 2
    ref, ans = (open(p, encoding="utf-8").read() for p in argv[1:])
    for v in check(ref, ans):
        print(f"[{v.verdict.upper()}] {v.claim}\n    why: {v.reason}")
        if v.evidence:
            print(f"    ref: {v.evidence}")
    om = omissions(ref, ans)
    if om:
        print("\nPossibly omitted from the answer:")
        for o in om:
            print(f"  - {o}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))