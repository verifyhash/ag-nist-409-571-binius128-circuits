# Symmetric Algebraic-Geometry Zero-NOT Boolean Circuits and Bristol Fashion Netlists for NIST B-409/K-409 (2,256 AND), NIST B-571/K-571 (3,315 AND), and Sub-5n GF(2^128) GHASH / Binius Tower (636 AND) at AD=1

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Four **100% symmetric** ($U = V$ on every rank-1 term) zero-NOT `{AND, XOR}` Boolean circuits, plain-text `(U, V, W)` bilinear decompositions, and native **Bristol Fashion** netlists at multiplicative depth `AD = 1`, completing our explicit algebraic-geometry instantiation of **all five NIST FIPS 186-4 binary elliptic-curve fields** (`B-163/K-163`, `B-233/K-233`, `B-283/K-283` in [`10.5281/zenodo.25114490`](https://doi.org/10.5281/zenodo.25114490), and now **`B-409/K-409`** and **`B-571/K-571`** here) alongside the **first explicit sub-$5n$ symmetric `GF(2^128)` multipliers** (`636` ANDs = $4.969n$) in both standard AES-GCM/GHASH polynomial basis and the **Wiedemann / Binius 7-level binary tower basis**.

Because every single local multiplication tensor used in this release is strictly **symmetric** ($u_k = v_k$ for all $k$), these explicit constructions directly improve the **symmetric bilinear complexity** $\mu_2^{\mathrm{sym}}(n)$ bounds of Ballet–Bonnecaze–Tukumuli (2016) and Ballet–Chaumine–Pieltant–Rambaud–Randriambololona–Rolland (2021, *Russian Math. Surveys*, Table 3) head-to-head—not only $\mu_2(n)$. None of the gate counts or ranks are claimed to be globally optimal.

## Verified Summary Table (All 4 Multipliers at `AD = 1`, 100% Symmetric $U = V$)

| Target Field / Basis | Curve | **AND (`AD=1`, $\mu_2^{\mathrm{sym}}$)** | XOR | Total Gates | GD | Prior Published Reference | Exact Proof |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- | :---: |
| **`GF(2^409)`** *(NIST B-409/K-409, $x^{409}+x^{87}+1$)* | $H_8 / \mathbb{F}_2$ ($g=28$) | **`2,256`** ($5.516n$) | `180,287` | `182,543` | `28` | `2,495` $\mu_2^{\mathrm{sym}}$ (BBT 2016 / Ballet et al. 2021 Table 3) — **`-239` ANDs (`-9.58%`)** | All $409^2$ pairs ($2^{818}$) |
| **`GF(2^571)`** *(NIST B-571/K-571, $x^{571}+x^{10}+x^5+x^2+1$)* | $H_8 / \mathbb{F}_2$ ($g=28$) | **`3,315`** ($5.806n$) | `329,501` | `332,816` | `31` | `3,566` $\mu_2^{\mathrm{sym}}$ (BBT 2016 / Ballet et al. 2021 Table 3) — **`-251` ANDs (`-7.04%`)** | All $571^2$ pairs ($2^{1142}$) |
| **`GF(2^128)`** *(AES-GCM / GHASH, $x^{128}+x^7+x^2+x+1$)* | $H_4 / \mathbb{F}_4$ ($g=6$) | **`636`** ($4.969n$) | `19,314` | `19,950` | `24` | `670` (our prior Hermitian release [`10.5281/zenodo.25113543`](https://doi.org/10.5281/zenodo.25113543), **`-34` ANDs**; Karatsuba-type hardware baseline: Find–Peralta IEEE TC 2019 uses fewer total XORs at higher AND count) | All $128^2$ pairs ($2^{256}$) |
| **`GF(2^128)`** *(Wiedemann / Binius 7-level tower)* | $H_4 / \mathbb{F}_4$ ($g=6$) | **`636`** ($4.969n$) | `19,246` | `19,882` | `25` | `2,187` ($3^7$ recursive Karatsuba tower); first explicit sub-$5n$ symmetric Binius tower circuit (higher XOR count than recursive tower; trades XORs for `3.44×` fewer ANDs at `AD=1`) | All $128^2$ pairs ($2^{256}$) |

*(Trade-off note: as with all algebraic-geometry bilinear circuits, these constructions optimize **multiplicative complexity (AND count)** at `AD = 1`—the dominant cost in MPC/FHE/ZK protocols—while incurring higher total XOR counts than Karatsuba-Ofman hardware circuits.)*

## Complete NIST FIPS 186-4 Binary ECC Sweep (`093` + `105`)

Combined with [`10.5281/zenodo.25114490`](https://doi.org/10.5281/zenodo.25114490), all five standardized NIST binary elliptic-curve fields now have explicit, algebraically verified zero-NOT circuits, `(U, V, W)` tensors, and Bristol Fashion netlists strictly improving Ballet–Bonnecaze–Tukumuli (2016) / Ballet et al. (2021, Table 3):

| NIST Binary Field | BBT 2016 / Ballet et al. 2021 ($\mu_2^{\mathrm{sym}}$) | **VerifyHash Explicit ANDs (`AD=1`)** | Reduction | Release / DOI |
| :--- | :---: | :---: | :---: | :--- |
| **`GF(2^163)`** *(B-163/K-163)* | `906` | **`846`** ($\mu_2$) | `-60` (`-6.6%`) | [`10.5281/zenodo.25114490`](https://doi.org/10.5281/zenodo.25114490) |
| **`GF(2^233)`** *(B-233/K-233)* | `1,340` | **`1,217`** ($\mu_2$) | `-123` (`-9.2%`) | [`10.5281/zenodo.25114490`](https://doi.org/10.5281/zenodo.25114490) |
| **`GF(2^283)`** *(B-283/K-283)* | `1,668` | **`1,491`** ($\mu_2$) | `-177` (`-10.6%`) | [`10.5281/zenodo.25114490`](https://doi.org/10.5281/zenodo.25114490) |
| **`GF(2^409)`** *(B-409/K-409)* | `2,495` | **`2,256`** ($\mu_2^{\mathrm{sym}}$) | **`-239` (`-9.6%`)** | **This release** |
| **`GF(2^571)`** *(B-571/K-571)* | `3,566` | **`3,315`** ($\mu_2^{\mathrm{sym}}$) | **`-251` (`-7.0%`)** | **This release** |

## Place Decompositions (All Local Tensors Strictly Symmetric $U = V$)

- **`GF(2^128)` (`636` ANDs on $H_4: y^4 + y = x^5$ over $\mathbb{F}_4$, $g = 6$, $\dim \mathcal{L}(138 P_\infty) = 133$):**
  - 4 affine $\mathbb{F}_4$-rational places $(0, y_0)$ with local Taylor orders $e = (1, 2, 3, 4)$ (`3 + 9 + 15 + 24 = 51` ANDs, 10 $\mathbb{F}_4$-degrees)
  - $P_\infty$ at order $e = 3$ (`15` ANDs, 3 $\mathbb{F}_4$-degrees)
  - 30 degree-2 places over $\mathbb{F}_4$ (`30 × 9 = 270` ANDs, 60 $\mathbb{F}_4$-degrees)
  - 20 degree-3 places over $\mathbb{F}_4$ (`20 × 15 = 300` ANDs, 60 $\mathbb{F}_4$-degrees)
  - Total: `10 + 3 + 60 + 60 = 133` $\mathbb{F}_4$-degrees, **`51 + 15 + 270 + 300 = 636` symmetric ANDs**.
  - The Binius tower circuit applies the exact $128 \times 128$ $\mathbb{F}_2$-isomorphism to the Wiedemann (1988) / Diamond–Posen (2023) 7-level binary tower $T_0 = \mathbb{F}_2$, $T_1 = T_0[X_0]/(X_0^2+X_0+1)$, $T_{k+1} = T_k[X_k]/(X_k^2 + X_{k-1} X_k + 1)$.
- **`GF(2^409)` (`2,256` ANDs on $H_8: y^8 + y = x^9$ over $\mathbb{F}_2$, $g = 28$, $\dim \mathcal{L}(872 P_\infty) = 845$):**
  - 3 rational places `(0,0)`, `(0,1)`, $P_\infty$ at symmetric short-product orders `(5, 3, 6)` (`11 + 5 + 14 = 30` ANDs, 14 deg)
  - 3 degree-2 places at order `e = 3` over $\mathbb{F}_4$ (`3 × 15 = 45` ANDs, 18 deg)
  - 2 degree-3 (`12` ANDs), 6 degree-5 (`78` ANDs), 83 degree-6 (`1,245` ANDs), 9 degree-7 (`198` ANDs, symmetric CRT rank-22), 27 degree-8 (`648` ANDs)
  - Total: `14 + 18 + 6 + 30 + 498 + 63 + 216 = 845` degrees, **`30 + 45 + 12 + 78 + 1,245 + 198 + 648 = 2,256` symmetric ANDs**.
- **`GF(2^571)` (`3,315` ANDs on $H_8: y^8 + y = x^9$ over $\mathbb{F}_2$, $g = 28$, $\dim \mathcal{L}(1196 P_\infty) = 1169$):**
  - 3 rational places at orders `(3, 6, 6)` (`5 + 14 + 14 = 33` ANDs, 15 deg)
  - 3 degree-2 places at order `e = 3` (`45` ANDs, 18 deg)
  - 2 degree-3 (`12` ANDs), 6 degree-5 (`78` ANDs), 83 degree-6 (`1,245` ANDs), 18 degree-7 (`396` ANDs), 27 degree-8 (`648` ANDs), 26 degree-10 (`858` ANDs, symmetric $\mathbb{P}^1(\mathbb{F}_4)$ CRT rank-33)
  - Total: `15 + 18 + 6 + 30 + 498 + 126 + 216 + 260 = 1,169` degrees, **`33 + 45 + 12 + 78 + 1,245 + 396 + 648 + 858 = 3,315` symmetric ANDs**.

## Independent Verification

```bash
sha256sum -c SHA256SUMS
python3 verify_nist409_571_binius128.py
```

`verify_nist409_571_binius128.py` uses only the Python standard library and verifies all 4 multipliers across `.slp`, `tensors/*.txt`, and `bristol/*.bristol`—checking zero NOT/dead gates, exact symmetry $U = V$, and exact multiplication across all $m^2$ basis pairs (proving exactness over all $2^{256}$, $2^{818}$, and $2^{1142}$ input pairs).

## References

- D. V. Chudnovsky and G. V. Chudnovsky, *Algebraic complexities and algebraic curves over finite fields*, J. Complexity **4**(4), 285–316 (1988).
- D. Wiedemann, *An iterated quadratic extension of $\mathrm{GF}(2)$*, Fibonacci Quarterly **26**(4), 290–295 (1988).
- H. Randriambololona, *Bilinear complexity of algebras and the Chudnovsky–Chudnovsky interpolation method*, J. Complexity **28**(4), 489–517 (2012).
- S. Ballet, A. Bonnecaze, and M. Tukumuli, *On the construction of elliptic Chudnovsky-type algorithms for multiplication in large extensions of finite fields*, J. Algebra Appl. **15**(1) (2016), arXiv:1303.7082.
- M. G. Find and R. Peralta, *Better circuit complexity for $\mathrm{GF}(2^n)$ multiplication*, IEEE Trans. Computers (2019).
- S. Ballet, J. Chaumine, J. Pieltant, M. Rambaud, H. Randriambololona, and R. Rolland, *On the tensor rank of multiplication in finite extensions of finite fields and related issues in algebraic geometry*, Russian Math. Surveys **76**(1), 29–94 (2021), arXiv:1906.07456.
- B. E. Diamond and J. Posen, *Succinct arguments over towers of binary fields* (Binius), IACR ePrint 2023/1784 (2023).
