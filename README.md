# Melancholy

[![en](https://img.shields.io/badge/lang-en-green.svg)](README.md)
[![zh](https://img.shields.io/badge/lang-zh-green.svg)](README.zh.md)

Code and corpus for *On the Authorship of "The Strings of Melancholy"*
(《四手联弹：〈哀弦篇〉著者考》) by Xin Xie and Haining Wang.

"The Strings of Melancholy" (哀弦篇) appeared in the Tokyo journal *Henan* in December 1908 under
the pen name Duying (独应) and is conventionally attributed to Zhou Zuoren alone. We read the
essay section by section with the function-character model of
[Xie, Li and Wang (2025)](https://doi.org/10.1093/llc/fqae084), which separates the classical
Chinese prose of Zhou Zuoren from that of his brother Lu Xun.

<img src="assets/axp.jpg" width="40%">

The opening page of the essay in *Henan*, no. 9, signed Duying (獨應).

## Reproduction

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python run.py
```

`run.py` reads `corpus/` and prints the readings of the six sections and of the whole essay, the
feature weights, the validation score and the checks on sole-authored prose. It also writes each
test text, with its features highlighted, to `visualization/`.

The paper's check on Zhou Zuoren's dated prose of 1904 to 1917 uses texts provided by Professor
Ogawa Toshiyasu (小川利康). They are not ours to redistribute, so that check is not part of this
repository.

## Citation

The model is described in:

```bibtex
@article{xie2025many,
  title   = {The many voices of Duying: revisiting the disputed essays between Lu Xun and Zhou Zuoren},
  author  = {Xie, Xin and Li, Jiangqiong and Wang, Haining},
  journal = {Digital Scholarship in the Humanities},
  volume  = {40},
  number  = {1},
  pages   = {338--353},
  year    = {2025},
  doi     = {10.1093/llc/fqae084}
}
```

## License

Code is released under the [MIT License](LICENSE). The texts in `corpus/` are in the public
domain.

## Contact

- [rwxiexin@shnu.edu.cn](mailto:rwxiexin@shnu.edu.cn) for general questions
- [hw56@iu.edu](mailto:hw56@iu.edu) for reproduction
