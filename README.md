# The Last Jump in Lehman's Dissection: Optimal Cutoff and Divisor Separation

**Author:** Gabriel Magalhães Nunes Guimarães · ORCID [0000-0001-6289-2233](https://orcid.org/0000-0001-6289-2233)  
**License:** CC-BY-4.0  
**Repository:** https://github.com/gabrielguimaraessani/lehman-last-jump  
**Status:** published on Zenodo (DOI: 10.5281/zenodo.25437125, https://zenodo.org/records/25437125).

Quantitative separation between covering the integers and covering the divisors at the last jump, with the constant 2√2 optimal, and a uniform cutoff K ≤ 190 that is optimal for the specified rule.

The manuscript (English version) is in [manuscrito/main.pdf](manuscrito/main.pdf). The supplement and code are also deposited on Zenodo: [10.5281/zenodo.25437125](https://zenodo.org/records/25437125).

## Contents

- `manuscrito/`: `main.tex`, `main.pdf` (18 pages), `figuras/separacao.pdf`, `referencias.bib`, and the supplement `suplemento.pdf` (5 pages) with its source `suplemento.tex`.
- `codigo/`: the ten verification programs, auxiliary modules and reference outputs.
- `dados/`: certificates (JSON) and table of sides.

Notes on this public copy: internal locators and names of internal notes were replaced in the copies of code and outputs by neutral labels, without changing any computation. The manuscript is the English version of the article after the second review round.

## Reproduce the verifications

Requires Python 3.10 or later, standard library only. From the repository root:

```sh
python3 -B codigo/reproduzir.py
```

Expected output: each of the ten tests reports that its output is identical, and the run ends with `OK. Todas as verificações finitas foram reproduzidas.` (program messages are in Portuguese). `sha256sum -c MANIFESTO.sha256` checks the whole tree.

The checks are finite verifications. They do not replace checking the proofs.

## Compile the manuscript

```sh
cd manuscrito
pdflatex -no-shell-escape main.tex        # run three times in total; the bibliography is inside main.tex
pdflatex -no-shell-escape suplemento.tex  # supplement
```

## Integrity

`MANIFESTO.sha256` lists the SHA-256 of every file in this repository:

```sh
sha256sum -c MANIFESTO.sha256
```

## Resources

The development, writing and programs were assisted by AI. Reproduction requires neither AI nor network access. Independent human mathematical review is still pending.

## License

This material is licensed under [Creative Commons Attribution 4.0 International (CC-BY-4.0)](https://creativecommons.org/licenses/by/4.0/). See [LICENSE](LICENSE).
