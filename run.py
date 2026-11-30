"""
Reproduce the results of *On the Authorship of "The Strings of Melancholy"*
(《四手联弹：〈哀弦篇〉著者考》).

    python run.py

p(LX) is the probability that a text is Lu Xun's, given that it is by Lu Xun or
Zhou Zuoren. Text inside quotation marks is masked before counting, and the
default denominator is the author's own Han characters.
"""

__author__ = "hw56@iu.edu"
__version__ = "1.0.0"
__license__ = "MIT"

import random
import re

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from utils import count_frequency, highlight_document, load_corpus

# fmt: off
FEATURES = ['诚', '于', '乃', '光', '原', '各', '必', '惟', '不', '随', '本',
            '全', '但', '徒', '别', '是', '为', '何', '多', '夫', '则', '之',
            '焉', '皆', '而', '矣', '及', '自然', '进而', '足以', '于是']
# fmt: on

HAN = re.compile(r"[一-鿿]")
QUOTE = re.compile(r"“(.*?)”", re.DOTALL)
MASK = "☒"
Z_LIMIT = 1.96  # density further than this from the training texts: no reading
MIN_LENGTH = 600  # Han characters; shorter texts get no reading
SECTION_LENGTH = 1750  # Han characters, about one section of the essay
SECTIONS = [f"哀弦篇_0{i}" for i in range(1, 7)] + ["哀弦篇", "望越篇"]
WORKS = [
    "文化偏至论",
    "科学史教篇",
    "摩罗诗力说",
    "说鈤",
    "童话研究",
    "童话略论",
    "《匈奴奇士录》序",
    "《红星佚史》序",
    "《黄蔷薇》序",
    "《秋草园日记》序",
    "江南考先生之一斑",
]
PREFACES = ["《匈奴奇士录》序", "《红星佚史》序", "《黄蔷薇》序"]


def mask_quotations(text: str) -> str:
    """Replace every character inside “...” with the mask, keeping the length."""
    return QUOTE.sub(lambda m: "“" + re.sub(r"\S", MASK, m.group(1)) + "”", text)


def han(text: str) -> int:
    return len(HAN.findall(text))


def length(text: str, denominator: str = "own") -> int:
    """own: Han characters; all: every character; han+mask: Han plus masks."""
    if denominator == "all":
        return len(re.sub(r"\s+", "", text))
    if denominator == "han+mask":
        return han(text) + text.count(MASK)
    return max(han(text), 1)


def frequencies(text: str, denominator: str = "own") -> list[float]:
    n = length(text, denominator)
    return [count / n for count in count_frequency(FEATURES, text)]


def density(text: str) -> float:
    """Share of the author's own Han characters taken up by the features."""
    return sum(count_frequency(FEATURES, text)) / length(text)


def fit(samples: list[dict], denominator: str = "own"):
    """Return the fitted model and the mean and SD of the training densities."""
    model = Pipeline(
        [
            ("scaler", StandardScaler()),
            (
                "classifier",
                LogisticRegression(C=1.0, solver="lbfgs", tol=1e-9, max_iter=int(1e9)),
            ),
        ]
    )
    model.fit(
        [frequencies(d["text"], denominator) for d in samples],
        [d["label"] for d in samples],
    )
    densities = np.array([density(d["text"]) for d in samples])
    return model, densities.mean(), densities.std(ddof=1)


def p_lx(model, text: str, denominator: str = "own") -> float:
    return float(model.predict_proba([frequencies(text, denominator)])[0][1])


def z_score(text: str, mean: float, sd: float) -> float:
    return (density(text) - mean) / sd


def caveat(text: str, z: float) -> str:
    if han(text) < MIN_LENGTH:
        return "  too short"
    return "  outside the model's range" if abs(z) > Z_LIMIT else ""


def work_of(title: str) -> str:
    return next((w for w in WORKS if title.startswith(w)), title)


def load() -> tuple[list[dict], list[dict], list[dict]]:
    """The corpus with quotations masked and each chunk assigned to its work."""
    splits = load_corpus()
    for split in splits:
        for d in split:
            d["raw"] = d["text"]
            d["text"] = mask_quotations(d["text"])
            d["work"] = work_of(d["title"])
    return splits


def by_work(samples: list[dict]) -> dict[tuple[str, str], str]:
    """Join the chunks of each work, in order."""
    works: dict[tuple[str, str], str] = {}
    for d in samples:
        key = (d["author"], d["work"])
        works[key] = works.get(key, "") + d["text"]
    return works


def blocks(text: str, size: int = SECTION_LENGTH) -> list[str]:
    """Consecutive blocks of `size` Han characters; a last block of 60% is kept."""
    out, buffer, n = [], [], 0
    for ch in text:
        buffer.append(ch)
        n += bool(HAN.match(ch))
        if n >= size:
            out.append("".join(buffer))
            buffer, n = [], 0
    if n >= size * 0.6:
        out.append("".join(buffer))
    return out


def heading(text: str) -> None:
    print(f"\n{text}\n{'-' * len(text)}")


def section_readings(train: list[dict], test: list[dict]) -> None:
    heading("Section readings")
    models = {d: fit(train, d) for d in ("own", "all", "han+mask")}
    _, mean, sd = models["own"]
    print(
        f"{'text':<10}{'Han':>7}{'quoted':>8}{'p(LX)':>8}{'all':>8}{'han+mask':>10}"
        f"{'z':>7}"
    )
    for title in SECTIONS:
        d = next(x for x in test if x["title"] == title)
        placed = d["raw"].count(MASK)  # masks already in the corpus file
        quoted = sum(han(q) for q in QUOTE.findall(d["raw"]))
        total = han(d["raw"]) + placed
        z = z_score(d["text"], mean, sd)
        p = {k: p_lx(models[k][0], d["text"], k) for k in models}
        print(
            f"{title:<10}{total:>7,}{(placed + quoted) / total:>8.1%}{p['own']:>8.3f}"
            f"{p['all']:>8.3f}{p['han+mask']:>10.3f}{z:>+7.2f}{caveat(d['text'], z)}"
        )


def feature_table(train: list[dict]) -> None:
    heading("Feature weights and frequency per thousand Han characters")
    model, _, _ = fit(train)
    classifier = model.named_steps["classifier"]
    weights = classifier.coef_[0]
    rates = {}
    for author in ("lx", "zzr"):
        text = "".join(d["text"] for d in train if d["author"] == author)
        rates[author] = [
            c / length(text) * 1000 for c in count_frequency(FEATURES, text)
        ]
    print(
        f"intercept {classifier.intercept_[0]:+.3f}; positive weights point to Lu Xun"
    )
    print(f"{'feature':<8}{'weight':>8}{'Lu Xun':>9}{'Zhou Zuoren':>13}")
    for i in sorted(range(len(FEATURES)), key=lambda i: -abs(weights[i])):
        print(
            f"{FEATURES[i]:<8}{weights[i]:>+8.3f}{rates['lx'][i]:>9.2f}"
            f"{rates['zzr'][i]:>13.2f}"
        )


def validation(train: list[dict], val: list[dict]) -> None:
    heading("Validation")
    model, _, _ = fit(train)
    predicted = model.predict([frequencies(d["text"]) for d in val])
    score = f1_score([d["label"] for d in val], predicted)
    print(
        f"F1 on {len(val)} validation chunks, Lu Xun as the positive class: {score:.3f}"
    )


def holdout(train: list[dict], val: list[dict]) -> None:
    heading("Whole-work holdout")
    print("each work is removed from training, the model refitted, the work read")
    for (author, work), text in sorted(by_work(train + val).items()):
        model, mean, sd = fit([d for d in train if d["work"] != work])
        z = z_score(text, mean, sd)
        print(
            f"{author.upper():<4}{work:<12}{han(text):>7,}{p_lx(model, text):>8.3f}"
            f"{z:>+7.2f}{caveat(text, z)}"
        )


def without_prefaces(train: list[dict], val: list[dict], test: list[dict]) -> None:
    heading("Refit without Zhou Zuoren's three translation prefaces")
    model, _, _ = fit([d for d in train if d["work"] not in PREFACES])
    works = by_work(train + val)
    texts = {work: works[("zzr", work)] for work in PREFACES}
    texts["three prefaces together"] = "".join(texts.values())
    for d in test:
        if d["title"] in ("哀弦篇_01", "哀弦篇"):
            texts[d["title"]] = d["text"]
    for name, text in texts.items():
        print(f"{name:<26}{han(text):>7,}{p_lx(model, text):>8.3f}")


def reference_blocks(train: list[dict], val: list[dict]) -> None:
    heading(f"Sole-authored prose in blocks of {SECTION_LENGTH:,} Han characters")
    print("each work is held out, cut into consecutive blocks, and read block by block")
    readings: dict[str, list[float]] = {"lx": [], "zzr": []}
    for (author, work), text in sorted(by_work(train + val).items()):
        model, mean, sd = fit([d for d in train if d["work"] != work])
        p = [
            p_lx(model, b) for b in blocks(text) if abs(z_score(b, mean, sd)) <= Z_LIMIT
        ]
        if p:
            readings[author] += p
            print(
                f"{author.upper():<4}{work:<12}{len(p):>3} block{'s' * (len(p) > 1)}"
                f"  {min(p):.3f} to {max(p):.3f}"
            )
    for author, name in (("lx", "Lu Xun"), ("zzr", "Zhou Zuoren")):
        p = np.array(readings[author])
        print(
            f"{name:<12}{p.size:>3} blocks  min {p.min():.3f}"
            f"  median {np.median(p):.3f}  max {p.max():.3f}"
            f"  at or above 0.90: {(p >= 0.9).sum()}"
        )


def window_spread(
    train: list[dict], val: list[dict], size: int = 616, draws: int = 60
) -> None:
    heading(f"Spread of readings at {size} Han characters, the length of 望越篇")
    print("random windows from each sole-authored work, the work held out; 5th to 95th")
    rng = random.Random(0)
    works = by_work(train + val)
    for author, name in (("lx", "Lu Xun"), ("zzr", "Zhou Zuoren")):
        readings = []
        for (a, work), text in works.items():
            index = [i for i, ch in enumerate(text) if HAN.match(ch)]
            if a != author or len(index) < size:
                continue
            model, mean, sd = fit([d for d in train if d["work"] != work])
            for _ in range(draws):
                start = rng.randrange(0, len(index) - size)
                window = text[index[start] : index[start + size - 1] + 1]
                if abs(z_score(window, mean, sd)) <= Z_LIMIT:
                    readings.append(p_lx(model, window))
        low, high = np.percentile(readings, [5, 95])
        print(f"{name:<12}{low:.3f} to {high:.3f}")


def highlight(train: list[dict], test: list[dict]) -> None:
    model, _, _ = fit(train)
    weights = model.named_steps["classifier"].coef_[0].tolist()
    for d in test:
        highlight_document(d["raw"], FEATURES, weights, d["title"])
    print("\nHighlighted texts written to visualization/")


if __name__ == "__main__":
    train, val, test = load()
    section_readings(train, test)
    feature_table(train)
    validation(train, val)
    holdout(train, val)
    without_prefaces(train, val, test)
    reference_blocks(train, val)
    window_spread(train, val)
    highlight(train, test)
