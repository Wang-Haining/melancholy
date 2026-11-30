"""
Helpers for loading the corpus, counting features and highlighting texts.
"""

__author__ = "hw56@iu.edu"
__version__ = "1.0.0"
__license__ = "MIT"

import re
from pathlib import Path

import matplotlib as mpl


def load_corpus(
    corpus_dir: str = "corpus",
) -> tuple[list[dict], list[dict], list[dict]]:
    """
    Load the train, val and test splits, each in file-name order.

    Files are named `{split}_{author}_{title}.txt`; test files carry no author.
    Each text is a dictionary keyed by 'author', 'label', 'text' and 'title'.
    """
    train, val, test = [], [], []
    for path in sorted(Path(corpus_dir).glob("*.txt")):
        split, _, rest = path.stem.partition("_")
        text = path.read_text(encoding="utf-8")
        if split == "test":
            test.append({"author": "", "label": "", "text": text, "title": rest})
            continue
        author, _, title = rest.partition("_")
        (train if split == "train" else val).append(
            {
                "author": author,
                "label": int(author == "lx"),
                "text": text,
                "title": title,
            }
        )
    return train, val, test


def count_frequency(character_ngrams: list[str], document: str) -> list[int]:
    """
    Count frequencies of Chinese function uni/bi/tri/4-grams from a text. A
    subordinate gram will not be counted twice if it is a part of a superior gram.
    For example, in "这是一个例子，用来展示在数'是'和'而是'时的区别。", we count "是"
    twice (not thrice) and "而是" once.

    Args:
      character_ngrams: a function ngram list with no duplication
      document: a document whose function ngram distribution is of interest

    Return:
      Count of the corresponding ngram wrt `function_ngrams`.

    Example:
      ```python
      > grams = ['几', '几几乎', '几几几乎']
      > count_frequency(grams, "几几几乎几几几乎几几几个个几几乎")
      > [3, 1, 2]
      ```
    """
    # check duplicates
    if len(set(character_ngrams)) != len(character_ngrams):
        raise RuntimeError("Remove duplicates in `function_ngrams`.")
    raw_count_dict = {g: len(re.findall(g, document)) for g in character_ngrams}

    adjusted_count_dict = {}
    max_n = max([len(gram) for gram in character_ngrams])
    for n in range(1, max_n + 1)[::-1]:  # tri/bi/uni/4-grams
        if n == max_n:
            adjusted_count_dict.update(
                {
                    gram: count
                    for gram, count in raw_count_dict.items()
                    if len(gram) == n
                }
            )
        else:
            longer_than_n_adjusted_count_dict_tmp = {
                gram: count
                for gram, count in adjusted_count_dict.items()
                if len(gram) > n
            }
            for gram in [gram for gram in character_ngrams if len(gram) == n]:
                deduct_count = 0
                for longer_gram in longer_than_n_adjusted_count_dict_tmp:
                    if gram in longer_gram:
                        multiplier = len(re.findall(gram, longer_gram))
                        deduct_count += (
                            longer_than_n_adjusted_count_dict_tmp.get(longer_gram)
                            * multiplier
                        )
                adjusted_count_dict.update(
                    {gram: raw_count_dict.get(gram) - deduct_count}
                )

    return [adjusted_count_dict.get(g) for g in character_ngrams]


def highlight_document(
    document: str, character_ngrams: list[str], weights: list[float], html_name: str
) -> None:
    """
    Highlight the given Chinese character ngrams in the document according to their
    weights and saves the highlighted document as an HTML file.

    Args: document: the original text document in which to highlight ngrams.
    character_ngrams: a list of character ngrams to be highlighted in the document.
    weights: a list of weights corresponding to the character ngrams. Positive
        weights are highlighted in seismic colormap and negative weights in Greys
        colormap. The intensity of the color depends on the absolute value of the
        weight.
    html_name: the name of the HTML file to save the highlighted document. The file
        will be saved in the current working directory.

    Returns:
        None. It saves the highlighted document in the `visualization` directory.
    """
    # supply color-blind hue
    cmap_positive = mpl.colormaps["seismic"]
    cmap_negative = mpl.colormaps["Greys"]

    # sort character_ngrams and weights by n in descending order
    character_ngrams, weights = zip(
        *sorted(zip(character_ngrams, weights, strict=False), key=lambda x: -len(x[0])),
        strict=False,
    )
    # hash Chinese characters to prevent operations on
    # a subtoken from impacting a longer ngram that contains the subtoken
    # (e.g., the subtoken 是 and the longer ngram 于是).
    hash2ngram = {hash(ngram): ngram for ngram in character_ngrams}

    max_weight = max(max(weights), abs(min(weights)))

    for ngram, weight in zip(character_ngrams, weights, strict=False):
        if ngram in document:
            if weight > 0:
                color = cmap_positive(abs(weight) / max_weight)
            elif weight < 0:
                color = cmap_negative(abs(weight) / max_weight)
            else:
                continue
            # convert the RGB color to RGBA with transparency
            # then to the appropriate CSS format
            color = mpl.colors.to_rgb(color)
            # alpha set to 0.5 for 50% transparency
            color = (
                f"rgba({int(color[0] * 255)}, "
                f"{int(color[1] * 255)}, {int(color[2] * 255)}, 0.5)"
            )
            document = document.replace(
                ngram,
                f"""<mark style="background-color:{color};">{hash(ngram)}</mark>""",
            )

    # convert newlines to HTML paragraph breaks
    document = document.replace("\n", "</p><p>")

    # add opening and closing paragraph tags
    document = f"<p>{document}</p>"

    # revert to ngrams
    for h, g in hash2ngram.items():
        document = document.replace(str(h), g)

    html_output = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
    </head>
    <body>
    {document}
    </body>
    </html>
    """
    Path("visualization").mkdir(exist_ok=True)
    Path(f"visualization/{html_name}.html").write_text(html_output, encoding="utf-8")
