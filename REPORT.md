\# Həftə 1 — Hesabat



Ad, soyad: Nurcahan Abbasova · Tələbə ID: 1 · Qrup: M656a1



Data: `sales\_1.csv`, 807 919 data sətri (başlıqla 807 920), 33.38 MB.



\## (a) Ən səmərəli format



| format | MB | yazma s | tam oxuma s | yalnız amount s |

|---|---|---|---|---|

| csv | 33.38 | - | 0.10 | 0.09 |

| jsonl | 81.53 | 5.84 | 8.73 | 8.68 |

| parquet (snappy) | 6.26 | 0.75 | 0.17 | 0.03 |

| parquet (zstd) | 3.87 | 0.78 | 0.15 | 0.04 |



Mənim datamda ən səmərəli format \*\*Parquet (zstd)\*\*-dir: 3.87 MB, yəni CSV-dən 8.6 dəfə, JSONL-dən 21 dəfə kiçikdir. `amount` sütununu oxumaq Parquet-də 0.03-0.04 s, JSONL-də 8.68 s-dir. Tam oxumada isə CSV (0.10 s) Parquet-dən (0.15-0.17 s) sürətli çıxdı, çünki 33 MB kiçik fayldır və pandas-ın C parser-i çox sürətlidir. JSONL CSV-dən 2.4 dəfə böyükdür (81.53 vs 33.38 MB), çünki hər sətirdə bütün sütun adları təkrarlanır. Parquet isə sütun-sütun saxlayır və eyni tipli dəyərlər yaxşı sıxılır. Ölçmələr üç dəfənin ortasıdır; kiçik fərqlər keş və sistem yükündən ola bilər.



\## (b) Vergüllü `store` dəyəri



`Bakı, Nərimanov` CSV-də dırnaq içində saxlanılır. Faylımdan nümunə:



`1,kitab,"Bakı, Nərimanov",68.78,2026-07-14`



CSV parser dırnaq daxilindəki vergülü ayırıcı kimi yox, mətnin bir hissəsi kimi oxuyur, ona görə sütunlar sürüşmür (hər sətirdə 5 sütun qalır).



\## (c) Ədədə çevrilməyən sətirlər



\- 2 385 sətirdə məbləğ vergüllə yazılıb (məs. `12,50`); `float()` bunu oxuya bilmir.

\- Onları atmadım: vergülü nöqtəyə çevirib saxladım. Düzəldildikdən sonra çevrilməyən sətir: \*\*0\*\*.

\- Bu sətirlərin cəmi 76 652.62, ümumi cəm 26 779 043.48-dir, yəni nəticənin təxminən \*\*0.29%-i\*\*. Atsaydım bu qədər itərdim.

\- DuckDB `DESCRIBE` `amount` sütununu `VARCHAR` təxmin etdi (`id` BIGINT, `sold\_at` DATE); səbəb məhz bu sətirlərdir.



\## Üç üsulun müqayisəsi



| üsul | saniyə | maks yaddaş (tracemalloc) |

|---|---|---|

| generator | 22.95 | 0.3 MB |

| pandas chunksize=100 000 | 17.46 | 7.9 MB |

| DuckDB | 0.76 | 0.0 MB\* |



Üçünün də cəmi 26 779 043.48-dir. Maksimum fərq təxminən 1.5e-8-dir; bu floating point toplama sırasından qaynaqlanır, səhv deyil. \*`tracemalloc` yalnız Python yaddaşını ölçür, DuckDB öz C++ yaddaşını işlətdiyi üçün 0.0 real deyil.



\## Maraqlı məsləhətlər (sınadıqlarım)



1\. \*\*`pyarrow ParquetFile(...).metadata`:\*\* faylın 807 919 sətri, 1 row group-u, ZSTD sıxışdırması və `amount` min/max (0.12 / 2526.33) olduğunu gördüm; Parquet-in içində statistika saxlanır.

2\. \*\*DuckDB `DESCRIBE`:\*\* CSV-nin tiplərini oxumadan görmək olur və `amount`-un `VARCHAR` çıxması vergüllü sətirləri üzə çıxardı.

3\. \*\*Sətir sayı və ilk sətirlər (`Measure-Object`, `Get-Content -TotalCount`):\*\* faylı Excel-də açmadan ölçüsünü və quruluşunu bildim.

