#!/usr/bin/env python3
"""American English check: finds UK spellings and UK terms in a project's English texts.

N3A Studios writes American English: color, center, gray, canceled. spec_coverage.py runs this on the specs and
the .md files in the project's root; it also runs on its own:

    python american_english.py FILE...

Code in markdown (`inline` and fenced blocks) is skipped, so a British word can be quoted on purpose.
Exit code 1 when it finds something. Python 3.8+, standard library only.
Adapted from DTM Mods' spec kit (MIT, see LICENSE).
"""
from __future__ import annotations

import os
import re
import sys
from dataclasses import dataclass

# -our words: colour -> color, with their endings (colours, coloured, colourful, favourite, behavioural, ...)
OUR = ("colour", "behaviour", "favour", "honour", "labour", "neighbour", "harbour", "rumour", "vapour", "flavour",
       "armour", "odour", "humour", "savour", "endeavour", "parlour", "rigour", "vigour", "saviour", "splendour",
       "tumour", "valour", "clamour", "candour", "ardour", "demeanour")
OUR_ENDINGS = ("", "s", "ed", "ing", "ful", "fully", "less", "able", "ably", "ite", "ites", "er", "ers", "al",
               "hood", "hoods", "y")
# -ise words: organise -> organize (organised, organising, organisation, fertiliser, ...)
ISE = ("organ", "real", "recogn", "priorit", "optim", "initial", "minim", "maxim", "custom", "summar", "synchron",
       "util", "apolog", "categor", "author", "final", "normal", "visual", "special", "standard", "sanit", "fertil",
       "pressur", "character", "emphas", "memor", "personal", "local", "central", "capital", "critic", "digit",
       "energ", "equal", "familiar", "general", "harmon", "ideal", "industrial", "mechan", "mobil", "modern",
       "monet", "neutral", "polar", "popular", "rational", "serial", "stabil", "steril", "subsid", "symbol",
       "theor", "vandal", "victim", "global", "hospital", "item", "marginal", "material", "motor", "random",
       "token", "econom")
ISE_ENDINGS = ("ise", "ised", "ises", "ising", "iser", "isers", "isation", "isations", "isable")
# -yse words: analyse -> analyze ("analyses" is also the plural of analysis, so it isn't listed)
YSE = ("anal", "paral", "catal", "dial")
YSE_ENDINGS = ("yse", "ysed", "ysing", "yser", "ysers")
# -re words: centre -> center
RE_WORDS = ("centre", "metre", "kilometre", "centimetre", "millimetre", "litre", "millilitre", "fibre", "theatre",
            "calibre", "sabre", "spectre", "sombre", "lustre", "meagre")
RE_ENDINGS = ("", "s", "d")
# everything else, with its forms
OTHER = {
    "travelled": "traveled", "travelling": "traveling", "traveller": "traveler", "travellers": "travelers",
    "cancelled": "canceled", "cancelling": "canceling", "labelled": "labeled", "labelling": "labeling",
    "modelled": "modeled", "modelling": "modeling", "levelled": "leveled", "levelling": "leveling",
    "fuelled": "fueled", "fuelling": "fueling", "signalled": "signaled", "signalling": "signaling",
    "totalled": "totaled", "totalling": "totaling", "channelled": "channeled", "tunnelled": "tunneled",
    "dialled": "dialed", "dialling": "dialing", "equalled": "equaled", "marvellous": "marvelous",
    "counsellor": "counselor", "jewellery": "jewelry",
    "tyre": "tire", "tyres": "tires", "plough": "plow", "ploughs": "plows", "ploughed": "plowed",
    "ploughing": "plowing", "aluminium": "aluminum", "grey": "gray", "greys": "grays", "greyed": "grayed",
    "greyish": "grayish", "programme": "program", "programmes": "programs", "catalogue": "catalog",
    "catalogues": "catalogs", "dialogue": "dialog", "dialogues": "dialogs", "analogue": "analog",
    "cheque": "check", "cheques": "checks", "kerb": "curb", "kerbs": "curbs", "storey": "story",
    "storeys": "stories", "licence": "license", "licences": "licenses", "defence": "defense",
    "offence": "offense", "pretence": "pretense", "practise": "practice", "practised": "practiced",
    "practises": "practices", "practising": "practicing", "mould": "mold", "moulds": "molds",
    "mouldy": "moldy", "manoeuvre": "maneuver", "manoeuvres": "maneuvers", "manoeuvred": "maneuvered",
    "manoeuvring": "maneuvering", "sceptical": "skeptical", "whilst": "while", "amongst": "among",
    "learnt": "learned", "enrol": "enroll", "enrolment": "enrollment", "fulfil": "fulfill",
    "fulfilment": "fulfillment", "skilful": "skillful", "wilful": "willful", "instalment": "installment",
    "instalments": "installments", "ageing": "aging", "judgement": "judgment", "judgements": "judgments",
    "acknowledgement": "acknowledgment", "draught": "draft", "cosy": "cozy", "yoghurt": "yogurt",
    "artefact": "artifact", "artefacts": "artifacts", "speciality": "specialty", "maths": "math",
    "fibreglass": "fiberglass", "pyjamas": "pajamas",
    # terms: the American word for the same thing
    "maize": "corn", "rapeseed": "canola", "lorry": "truck", "lorries": "trucks", "petrol": "gasoline",
    "windscreen": "windshield", "windscreens": "windshields", "spanner": "wrench", "spanners": "wrenches",
    "fortnight": "two weeks", "fortnights": "two-week periods",
}
# UK terms of two words; group 1 keeps the plural
PHRASES = (
    (r"catch[ -]crop(s?)", r"cover crop\1"),
    (r"oilseed rape", r"canola"),
    (r"muck spreader(s?)", r"manure spreader\1"),
    (r"silage clamp(s?)", r"bunker silo\1"),
    (r"car park(s?)", r"parking lot\1"),
)


def _words():
    words = dict(OTHER)
    for w in OUR:
        for e in OUR_ENDINGS:
            words[w + e] = w[:-3] + "or" + e
    for stem in ISE:
        for e in ISE_ENDINGS:
            words[stem + e] = stem + "iz" + e[2:]
    for stem in YSE:
        for e in YSE_ENDINGS:
            words[stem + e] = stem + "yz" + e[2:]
    for w in RE_WORDS:
        for e in RE_ENDINGS:
            words[w + e] = w[:-2] + "er" + ("ed" if e == "d" else e)
    return words


WORDS = _words()
WORD_RE = re.compile(r"(?<![A-Za-z0-9_])[A-Za-z]+(?![A-Za-z0-9_])")
PHRASE_RES = [(re.compile(r"(?<![A-Za-z])" + p + r"(?![A-Za-z])", re.I), us) for p, us in PHRASES]


@dataclass
class Hit:
    file: str
    line: int
    british: str
    american: str

    def message(self):
        return f"'{self.british}' is British English: write '{self.american}' (N3A Studios uses American English)"


def match_case(src, dst):
    if len(src) > 1 and src.isupper():
        return dst.upper()
    if src[:1].isupper():
        return dst[:1].upper() + dst[1:]
    return dst


def find(text):
    """[(offset, british, american)] in text."""
    found = []
    for rx, us in PHRASE_RES:
        for m in rx.finditer(text):
            found.append((m.start(), m.group(0), match_case(m.group(0), m.expand(us))))
    for m in WORD_RE.finditer(text):
        us = WORDS.get(m.group(0).lower())
        if us:
            found.append((m.start(), m.group(0), match_case(m.group(0), us)))
    return sorted(found)


def shown(path):
    try:
        path = os.path.relpath(path)
    except ValueError:
        pass
    return path.replace(os.sep, "/")


def _hits(path, line, text):
    return [Hit(shown(path), line + text[:off].count("\n"), uk, us) for off, uk, us in find(text)]


def scan_text(path, markdown=None):
    """Any text file; in markdown (by default: a .md file) code spans and fenced blocks are skipped."""
    if markdown is None:
        markdown = path.lower().endswith(".md")
    try:
        with open(path, "rb") as fh:
            text = fh.read().decode("utf-8-sig", errors="replace")
    except OSError:
        return []
    hits, fence = [], False
    for no, line in enumerate(text.splitlines(), 1):
        if markdown:
            if line.strip().startswith(("```", "~~~")):
                fence = not fence
                continue
            if fence:
                continue
            line = re.sub(r"`[^`]*`", " ", line)
            line = re.sub(r"\]\([^)]*\)|https?://\S+", " ", line)   # link targets and addresses
        hits += _hits(path, no, line)
    return hits


def scan_project(root, specs_dir):
    """Every hit in the .md files in the project's root and in its specs folder."""
    hits = []
    for folder in (root, specs_dir):
        for name in sorted(os.listdir(folder)):
            if name.lower().endswith(".md"):
                hits += scan_text(os.path.join(folder, name))
    return hits


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        return 0 if args else 2
    hits = [h for f in args for h in scan_text(f)]
    for h in hits:
        print(f"{h.file}:{h.line}: {h.message()}")
    print(f"{len(hits)} British spelling(s) or term(s)" if hits else "American English: nothing British found")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
