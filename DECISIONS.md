\# Qərar jurnalı



\## 1. Vergüllü məbləği atmaq əvəzinə düzəltdim



\- \*\*Seçdim:\*\* `12,50` kimi məbləğləri vergülü nöqtəyə çevirib hesaba qatdım.

\- \*\*Rədd etdim:\*\* bu sətirləri atmağı.

\- \*\*Niyə:\*\* mənim datamda 2 385 sətir vergüllü idi, cəmi 76 652.62 məbləğ, yəni ümumi cəmin (26 779 043.48) təxminən 0.29%-i. Atsaydım real satışlar itərdi. Düzəldəndən sonra çevrilməyən sətir 0 qaldı.



\## 2. Saxlama formatı: Parquet (zstd)



\- \*\*Seçdim:\*\* Parquet (zstd).

\- \*\*Rədd etdim:\*\* CSV, JSONL və Parquet (snappy).

\- \*\*Niyə:\*\* ölçmələrimdə zstd 3.87 MB idi, snappy 6.26 MB, CSV 33.38 MB, JSONL 81.53 MB. `amount` sütununu oxumaq 0.04 s idi (CSV-də 0.09 s, JSONL-də 8.68 s). Tam oxumada CSV (0.10 s) bir az sürətli çıxdı, amma bu datada ölçü və sütun oxuması daha vacibdir.



\## 3. Böyük faylda aqreqasiya üçün DuckDB



\- \*\*Seçdim:\*\* DuckDB (SQL ilə).

\- \*\*Rədd etdim:\*\* sətir-sətir generator və pandas `chunksize`.

\- \*\*Niyə:\*\* eyni cəmi (26 779 043.48) DuckDB 0.76 s-də, pandas 17.46 s-də, generator 22.95 s-də hesabladı. Generator ən az Python yaddaşı işlətdi (0.3 MB), ona görə yaddaş kritik olsa, onu seçərdim, amma bu datada (33 MB) yaddaş problem deyil.



\## 4. `chunksize=100 000`



\- \*\*Seçdim:\*\* 100 000 sətirlik hissələr.

\- \*\*Rədd etdim:\*\* bütün faylı birdən oxumağı.

\- \*\*Niyə:\*\* 807 919 sətir təxminən 9 hissəyə bölünür, tracemalloc ilə maksimum Python yaddaşı 7.9 MB oldu.

