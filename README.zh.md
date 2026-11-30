# Melancholy

[![en](https://img.shields.io/badge/lang-en-green.svg)](README.md)
[![zh](https://img.shields.io/badge/lang-zh-green.svg)](README.zh.md)

《四手联弹：〈哀弦篇〉著者考》（谢鑫、王海宁）的代码与语料。

《哀弦篇》1908 年 12 月刊于东京《河南》杂志，署名“独应”，向被视为周作人独著。本文沿用
[Xie, Li and Wang (2025)](https://doi.org/10.1093/llc/fqae084) 区分周氏兄弟文言文体的虚字模型，逐节考察全篇。

<img src="assets/axp.jpg" width="40%">

《河南》第 9 期所刊《哀弦篇》首页，署“独应”。

## 复现

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python run.py
```

`run.py` 读取 `corpus/`，输出六节与全篇的读数、特征权重、验证成绩，以及对两人独著所做的各项检验，并把各篇待判文本的特征高亮写入
`visualization/`。

文中周作人 1904 至 1917 年编年散文的检验，所用文本由小川利康教授提供，我们无权再分发，故不在本库之内。

## 引用

模型见：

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

## 许可

代码以 [MIT 许可](LICENSE)发布。`corpus/` 中的文本属公有领域。

## 联系

- 一般问题：[rwxiexin@shnu.edu.cn](mailto:rwxiexin@shnu.edu.cn)
- 复现问题：[hw56@iu.edu](mailto:hw56@iu.edu)
