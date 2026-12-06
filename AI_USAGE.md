# AI istifadəsi



Bu tapşırıqda süni intellekt köməkçisindən istifadə etdim. Onu əsasən tapşırığı və mövzunu başa düşmək, mühitin qurulması zamanı çıxan xətaları həll etmək və kodun məntiqini öyrənmək üçün işlətdim. Kod skriptlərinin ilkin şablonları və hesabat/qərar jurnalı mətnlərinin qaralaması da bu köməklə hazırlanıb. Skriptləri öz kompüterimdə işlətdim, ölçmələri apardım, ekran görüntülərini çəkdim və bütün rəqəmlər mənim `sales_1.csv` datamdan və ölçmələrimdəndir.



## Başa düşdüyüm hissələr



### 0. Ümumi mənzərə: nə etdim, niyə etdim, hansı ardıcıllıqla



**Tapşırığın məqsədi:** 800 mindən çox sətirlik satış faylını (CSV) müxtəlif üsullarla oxuyub emal etmək, hansı formatın və hansı üsulun daha səmərəli olduğunu öz ölçmələrimlə göstərmək idi.



**Addımlar sırayla:**



1. **Qovluq və mühit qurdum** (`de-w1-1`, `src`, `screenshots`, virtual mühit `.venv`). *Niyə:* hər layihə öz təcrid olunmuş mühitində işləməlidir ki, kitabxanalar başqa proqramlarla qarışmasın. Tapşırıq da qovluq adlarını tələb edirdi.

2. **`pandas`, `pyarrow`, `duckdb` quraşdırdım və `requirements.txt` yaratdım.** *Niyə:* müəllim eyni mühiti təkrar qura bilsin deyə.

3. **`.gitignore` yazdım.** *Niyə:* böyük data faylları (`.csv`, `.jsonl`, `.parquet`) GitHub-a yüklənməməlidir, tapşırıq bunu qadağan edir.

4. **Git repozitoriyası açıb GitHub-a bağladım** (`de-w1-1`). *Niyə:* işimin addım-addım görüldüyünü göstərən commit tarixçəsi lazım idi (ən azı 5 commit).

5. **Generatoru öz ID-mlə (1) işlətdim.** Nəticə: 807 919 sətir, 33.38 MB. *Niyə:* data hər tələbə üçün fərdidir, müəllim eyni ID ilə yoxlayır.

6. **Faylı generator funksiyası ilə sətir-sətir oxudum** (`step3_generator.py`) və kateqoriya × mağaza üzrə cəmi hesabladım. 2 385 sətirdə məbləğ vergüllə yazılıb ədədə çevrilmirdi; vergülü nöqtəyə çevirib saxladım. *Niyə:* sətirləri atsaydım ümumi cəmin təxminən 0.29%-i itərdi. Cəm: 26 779 043.48, maksimum yaddaş 0.19 MB.

7. **Faylı üç formata çevirib ölçdüm** (`step4_formats.py`): JSONL, Parquet snappy, Parquet zstd. Ölçdüm: fayl ölçüsü, yazma vaxtı, tam oxuma vaxtı, yalnız `amount` oxuma vaxtı (hər biri 3 ölçmənin ortası). *Niyə:* hansı formatın mənim datamda ən səmərəli olduğunu rəqəmlə sübut etmək üçün. Nəticə: Parquet zstd ən kiçik (3.87 MB).

8. **Eyni hesablamanı üç üsulla etdim** (`step5_three_ways.py`): generator, pandas `chunksize`, DuckDB. *Niyə:* nəticələrin eyni olduğunu və sürət/yaddaş fərqini görmək üçün. Cəm hər üçündə eyni çıxdı (26 779 043.48), DuckDB ən sürətli (0.76 s).

9. **İki əlavə alət sınadım:** Parquet metadata və DuckDB `DESCRIBE`. *Niyə:* tapşırıq ən azı iki "maraqlı məsləhət" alətini sınamağı tələb edirdi; həm də faylın içini daha yaxşı başa düşdüm.

10. **Hər mərhələdə ekran görüntüsü çəkdim** (`whoami`, `date`, ID görünür). *Niyə:* işi məhz mənim etdiyimi göstərən sübut tələb olunur.

11. **Hər mərhələdən sonra commit və push etdim.** *Niyə:* iş bir dəfəyə deyil, addım-addım görülsün.

12. **Axırda `REPORT.md`, `DECISIONS.md`, `AI_USAGE.md` yazdım.** *Niyə:* rəqəmləri izah etmək, hansı qərarı niyə verdiyimi göstərmək və AI istifadəsini açıq yazmaq üçün. Bunları ən sona saxladım, çünki rəqəmlər əvvəlki addımlardan gəlir.



**Qısa nəticə:** Mənim datamda Parquet (zstd) ən kiçik və tək sütun oxumada ən sürətli formatdır, DuckDB isə böyük faylda aqreqasiya üçün ən sürətli üsuldur. Generator ən az yaddaş işlədir, amma ən yavaşdır.



### 1. Generator nədir və niyə yaddaş az işləyir

Adi funksiya işini bitirib bütün nəticəni birdən qaytarır. Generator isə `yield` ilə **hər dəfə bir dəyər** verir və dayanır; növbəti dəyər istənəndə qaldığı yerdən davam edir. `read_rows` funksiyası CSV-ni bir sətir oxuyur, `yield` edir, emal olunur, sonra növbəti sətir oxunur. Beləliklə 807 919 sətir heç vaxt eyni anda yaddaşda olmur. Buna görə `tracemalloc` maksimum cəmi 0.19 MB göstərdi, halbuki fayl 33.38 MB-dır. Analoji: kitabı bütöv əzbərləmək əvəzinə səhifə-səhifə oxuyub, oxuduğunu unutmaq.



### 2. Niyə bəzi məbləğlər ədədə çevrilmir

`float("68.78")` işləyir, çünki Python onluq ayırıcı kimi **nöqtə** tanıyır. `float("12,50")` isə `ValueError` verir, çünki vergül tanınmır. Generator faylında məbləğlərin təxminən 0.3%-i vergüllə yazılır. Mənim datamda bu, **2 385 sətir** oldu. Kodda `try/except` var: əvvəl `float(raw)` cəhd edilir; xəta olarsa vergül nöqtə ilə əvəz olunur (`raw.replace(",", ".")`) və yenidən çevrilir. Bu sətirlərin cəmi 76 652.62 idi, ümumi cəmin (26 779 043.48) təxminən 0.29%-i. Atsaydım real satışlar itərdi, ona görə düzəltdim. Düzəldəndən sonra çevrilməyən sətir 0 qaldı.



### 3. `defaultdict` və qruplaşdırma

`totals = defaultdict(float)` lüğətdir, amma olmayan açar istənəndə səhv vermir, `0.0` ilə başlayır. Açar `(kateqoriya, mağaza)` cütüdür. Hər sətirdə `totals[(category, store)] += amt` yazıram. Beləcə 6 kateqoriya × 4 mağaza = 24 qrupun cəmi yığılır. Lüğətdə cəmi 24 element olduğu üçün yaddaş çox azdır.



### 4. `tracemalloc` nəyi ölçür

O, **yalnız Python-un ayırdığı yaddaşı** izləyir və `get_traced_memory()` ilə maksimum (peak) dəyəri verir. C/C++ ilə yazılmış kitabxanaların (məsələn DuckDB) öz yaddaşını görmür. Ona görə DuckDB üçün 0.0 MB çıxdı; bu, real yaddaş deyil, ölçü aləti onu görmür.



### 5. Niyə `"Bakı, Nərimanov"` sütunları sürüşdürmür

CSV-də sütunlar vergüllə ayrılır. Dəyərin içində vergül olarsa, tək başına oxunsa, sütun sayı artardı. Ona görə CSV standartı belə dəyəri **dırnaq içinə** alır: `1,kitab,"Bakı, Nərimanov",68.78,2026-07-14`. Parser dırnaq içindəki vergülü ayırıcı yox, mətnin hissəsi kimi görür. Nəticədə hər sətirdə 5 sütun qalır. Python-un `csv` modulu və pandas bunu avtomatik bilir.



### 6. Üç format: CSV, JSONL, Parquet

- **CSV:** sadə mətn, hər sətir bir qeyd. Mənim datamda 33.38 MB.

- **JSONL (JSON Lines):** hər sətir ayrıca JSON obyektidir və **hər sətirdə sütun adları təkrar yazılır** (`"category":..., "store":...`). Buna görə 81.53 MB oldu, yəni CSV-dən 2.4 dəfə böyük.

- **Parquet:** məlumatı **sütun-sütun** saxlayır. Eyni sütunun dəyərləri bir yerdə olduğu üçün (məsələn `store` sütununda cəmi 4 fərqli ad) çox yaxşı sıxılır. Həm də `amount` kimi bir sütunu oxumaq üçün qalan sütunlara toxunmaq lazım olmur. Mənim datamda 3.87 MB (zstd) və 6.26 MB (snappy).



### 7. Snappy və zstd fərqi

Hər ikisi sıxışdırma alqoritmidir. Snappy daha sürətli, amma daha az sıxır; zstd bir az daha çox sıxır. Mənim datamda zstd 3.87 MB, snappy 6.26 MB oldu, sürət isə demək olar ki, eyni idi (yazma 0.78 s və 0.75 s).



### 8. Benchmark necə ölçülür

`avg3` funksiyası eyni işi 3 dəfə işlədir, hər dəfə `time.perf_counter()` ilə vaxtı ölçür və ortasını götürür. Bir ölçmə təsadüfən yavaş ola bilər (keş, kompüterin yükü), ortalama bunu azaldır. Əvvəlki və sonrakı işlətmələrdə rəqəmlərin bir az fərqlənməsi buna görədir. Maraqlı müşahidə: tam oxumada CSV (0.10 s) Parquet-dən (0.15-0.17 s) sürətli çıxdı, çünki 33 MB kiçik fayldır və pandas-ın CSV oxuyucusu çox optimallaşdırılıb. Parquet-in üstünlüyü ölçüdə və tək sütun oxumasında görünür (`amount`: 0.03-0.04 s, JSONL-də 8.68 s).



### 9. Üç üsulun fərqi

- **Generator:** Python-da sətir-sətir döngü; ən az yaddaş (0.3 MB), amma ən yavaş (22.95 s), çünki hər sətir ayrıca emal olunur.

- **pandas `chunksize`:** fayl 100 000 sətirlik hissələrlə oxunur, hər hissədə `groupby().sum()` edilir, sonda hissələr birləşdirilib yenidən toplanır. Vektorlaşdırma sayəsində daha sürətli (17.46 s), yaddaş 7.9 MB.

- **DuckDB:** SQL sorğusu, C++ ilə yazılıb və paralel işləyir; ən sürətli (0.76 s).



### 10. Niyə nəticələrdə 1.5e-8 fərq var

Kompüterdə kəsr ədədlər təqribi saxlanılır (floating point). Toplama sırası dəyişəndə çox kiçik yuvarlaqlaşdırma fərqləri yaranır. Generator sətirləri ardıcıl toplayır, pandas hissə-hissə, DuckDB paralel; toplama sırası fərqlidir, ona görə 1e-8 dərəcəsində fərq çıxır. Bu səhv deyil: cəmlər 2 onluq işarəyə qədər eynidir (26 779 043.48).



### 11. DuckDB `DESCRIBE` və Parquet metadata

`DESCRIBE` CSV-ni oxuyub hər sütunun tipini təxmin edir. `amount` sütununu **VARCHAR** (mətn) kimi təxmin etdi, çünki 2 385 sətirdə vergüllü dəyər var və bunlar ədəd deyil. `id` BIGINT, `sold_at` DATE çıxdı. Parquet metadata isə faylın içindəki məlumatı göstərir: 807 919 sətir, 1 row group (data bloku), ZSTD sıxışdırması, `amount` üçün min 0.12 və max 2526.33. Bu statistikalar sorğuların bəzi hissələri oxumadan keçməsinə kömək edir.



## Nə öyrəndim



### Data mühəndisliyi üzrə

1. **Böyük faylı bütöv yükləmək lazım deyil.** Generator ilə 33.38 MB-lıq faylı sətir-sətir oxuyanda maksimum yaddaş cəmi 0.19 MB oldu. Bu, fayl bir neçə GB olsa da işləyəcək üsuldur.

2. **Data həmişə təmiz olmur.** Mənim datamda 807 919 sətrin 2 385-i (təxminən 0.3%) vergüllü məbləğ idi. Sətirləri atmaq asan yoldur, amma ümumi cəmin təxminən 0.29%-ni (76 652.62) itirərdim. Əvvəl səbəbi tapıb sonra düzəltmək lazımdır.

3. **Format seçimi nəticəyə təsir edir.** Eyni data CSV-də 33.38 MB, JSONL-də 81.53 MB, Parquet (zstd)-də 3.87 MB oldu. JSONL sütun adlarını hər sətirdə təkrarladığı üçün böyükdür; Parquet sütun-sütun saxladığı üçün kiçikdir.

4. **"Ən sürətli" həmişə eyni format deyil.** Tam oxumada CSV (0.10 s) Parquet-dən (0.15-0.17 s) sürətli çıxdı, amma yalnız `amount` sütununu oxumaqda Parquet 0.03-0.04 s ilə qat-qat üstün idi. Yəni nəticə datanın ölçüsündən və nə oxuduğumdan asılıdır.

5. **Alətin seçimi işin sürətini dəyişir.** Eyni hesablama generatorla 22.95 s, pandas `chunksize` ilə 17.46 s, DuckDB ilə 0.76 s çəkdi. Üçü də eyni cəmi (26 779 043.48) verdi.

6. **Ölçü alətinin də məhdudiyyəti var.** `tracemalloc` DuckDB-nin yaddaşını görmür (0.0 MB göstərdi), ona görə bu rəqəmə real yaddaş kimi baxmaq olmaz.

7. **Float rəqəmlərdə toplama sırası kiçik fərq yaradır.** Üç üsul arasında təxminən 1.5e-8 fərq çıxdı; bu səhv deyil, cəmlər yuvarlaqlaşdırdıqda eynidir.

8. **Benchmark bir dəfə ölçülməməlidir.** İlk işlətmədə CSV 0.20/0.32 s, ikincidə 0.10/0.09 s çıxdı. Ona görə 3 ölçmənin ortasını götürmək və nəticələri ehtiyatla şərh etmək lazımdır.

9. **Faylın içinə baxmaq olar.** Parquet metadata ilə sətir sayını (807 919), row group sayını (1), sıxışdırmanı (ZSTD) və `amount` min/max (0.12 / 2526.33) gördüm. DuckDB `DESCRIBE` isə `amount`-u VARCHAR təxmin etdi və vergüllü sətirlərin varlığını üzə çıxardı.



### Praktik bacarıqlar

10. **Virtual mühit və `requirements.txt`:** layihənin kitabxanalarını təcrid etmək və başqasının eyni mühiti qura bilməsi üçün.

11. **Git ilə işləmək:** `add` nəyi saxlayacağımı seçir, `commit` dəyişikliyi lokal yadda saxlayır, `push` onu GitHub-a göndərir. `.gitignore` ilə böyük data fayllarının repoya düşməsinin qarşısını aldım.

12. **Windows/PowerShell xüsusiyyətləri:** `Get-Content` kodlaşdırmanı təxmin edir və UTF-8 faylda hərfləri pozur (`-Encoding utf8` ilə düzəldi); uzun Python əmrini dırnaqla yazmaq əvəzinə faylda saxlamaq daha etibarlıdır.

13. **Hesabatı rəqəmlə yazmaq:** hər iddianı öz ölçdüyüm rəqəmlə dəstəkləməyi və tapşırığın dediyi hər bəndi (a, b, c) ayrıca yoxlamağı öyrəndim.

### 7. Snappy və zstd fərqi

Hər ikisi sıxışdırma alqoritmidir. Snappy daha sürətli, amma daha az sıxır; zstd bir az daha çox sıxır. Mənim datamda zstd 3.87 MB, snappy 6.26 MB oldu, sürət isə demək olar ki, eyni idi (yazma 0.78 s və 0.75 s).

### 8. Benchmark necə ölçülür

`avg3` funksiyası eyni işi 3 dəfə işlədir, hər dəfə `time.perf_counter()` ilə vaxtı ölçür və ortasını götürür. Bir ölçmə təsadüfən yavaş ola bilər (keş, kompüterin yükü), ortalama bunu azaldır. Əvvəlki və sonrakı işlətmələrdə rəqəmlərin bir az fərqlənməsi buna görədir. Maraqlı müşahidə: tam oxumada CSV (0.10 s) Parquet-dən (0.15-0.17 s) sürətli çıxdı, çünki 33 MB kiçik fayldır və pandas-ın CSV oxuyucusu çox optimallaşdırılıb. Parquet-in üstünlüyü ölçüdə və tək sütun oxumasında görünür (`amount`: 0.03-0.04 s, JSONL-də 8.68 s).

### 9. Üç üsulun fərqi

- **Generator:** Python-da sətir-sətir döngü; ən az yaddaş (0.3 MB), amma ən yavaş (22.95 s), çünki hər sətir ayrıca emal olunur.
- **pandas `chunksize`:** fayl 100 000 sətirlik hissələrlə oxunur, hər hissədə `groupby().sum()` edilir, sonda hissələr birləşdirilib yenidən toplanır. Vektorlaşdırma sayəsində daha sürətli (17.46 s), yaddaş 7.9 MB.
- **DuckDB:** SQL sorğusu, C++ ilə yazılıb və paralel işləyir; ən sürətli (0.76 s).

### 10. Niyə nəticələrdə 1.5e-8 fərq var

Kompüterdə kəsr ədədlər təqribi saxlanılır (floating point). Toplama sırası dəyişəndə çox kiçik yuvarlaqlaşdırma fərqləri yaranır. Generator sətirləri ardıcıl toplayır, pandas hissə-hissə, DuckDB paralel; toplama sırası fərqlidir, ona görə 1e-8 dərəcəsində fərq çıxır. Bu səhv deyil: cəmlər 2 onluq işarəyə qədər eynidir (26 779 043.48).

### 11. DuckDB `DESCRIBE` və Parquet metadata

`DESCRIBE` CSV-ni oxuyub hər sütunun tipini təxmin edir. `amount` sütununu **VARCHAR** (mətn) kimi təxmin etdi, çünki 2 385 sətirdə vergüllü dəyər var və bunlar ədəd deyil. `id` BIGINT, `sold_at` DATE çıxdı. Parquet metadata isə faylın içindəki məlumatı göstərir: 807 919 sətir, 1 row group (data bloku), ZSTD sıxışdırması, `amount` üçün min 0.12 və max 2526.33. Bu statistikalar sorğuların bəzi hissələri oxumadan keçməsinə kömək edir.

## Nə öyrəndim

### Data mühəndisliyi üzrə

1. **Böyük faylı bütöv yükləmək lazım deyil.** Generator ilə 33.38 MB-lıq faylı sətir-sətir oxuyanda maksimum yaddaş cəmi 0.19 MB oldu. Bu, fayl bir neçə GB olsa da işləyəcək üsuldur.
2. **Data həmişə təmiz olmur.** Mənim datamda 807 919 sətrin 2 385-i (təxminən 0.3%) vergüllü məbləğ idi. Sətirləri atmaq asan yoldur, amma ümumi cəmin təxminən 0.29%-ni (76 652.62) itirərdim. Əvvəl səbəbi tapıb sonra düzəltmək lazımdır.
3. **Format seçimi nəticəyə təsir edir.** Eyni data CSV-də 33.38 MB, JSONL-də 81.53 MB, Parquet (zstd)-də 3.87 MB oldu. JSONL sütun adlarını hər sətirdə təkrarladığı üçün böyükdür; Parquet sütun-sütun saxladığı üçün kiçikdir.
4. **"Ən sürətli" həmişə eyni format deyil.** Tam oxumada CSV (0.10 s) Parquet-dən (0.15-0.17 s) sürətli çıxdı, amma yalnız `amount` sütununu oxumaqda Parquet 0.03-0.04 s ilə qat-qat üstün idi. Yəni nəticə datanın ölçüsündən və nə oxuduğumdan asılıdır.
5. **Alətin seçimi işin sürətini dəyişir.** Eyni hesablama generatorla 22.95 s, pandas `chunksize` ilə 17.46 s, DuckDB ilə 0.76 s çəkdi. Üçü də eyni cəmi (26 779 043.48) verdi.
6. **Ölçü alətinin də məhdudiyyəti var.** `tracemalloc` DuckDB-nin yaddaşını görmür (0.0 MB göstərdi), ona görə bu rəqəmə real yaddaş kimi baxmaq olmaz.
7. **Float rəqəmlərdə toplama sırası kiçik fərq yaradır.** Üç üsul arasında təxminən 1.5e-8 fərq çıxdı; bu səhv deyil, cəmlər yuvarlaqlaşdırdıqda eynidir.
8. **Benchmark bir dəfə ölçülməməlidir.** İlk işlətmədə CSV 0.20/0.32 s, ikincidə 0.10/0.09 s çıxdı. Ona görə 3 ölçmənin ortasını götürmək və nəticələri ehtiyatla şərh etmək lazımdır.
9. **Faylın içinə baxmaq olar.** Parquet metadata ilə sətir sayını (807 919), row group sayını (1), sıxışdırmanı (ZSTD) və `amount` min/max (0.12 / 2526.33) gördüm. DuckDB `DESCRIBE` isə `amount`-u VARCHAR təxmin etdi və vergüllü sətirlərin varlığını üzə çıxardı.

### Praktik bacarıqlar

10. **Virtual mühit və `requirements.txt`:** layihənin kitabxanalarını təcrid etmək və başqasının eyni mühiti qura bilməsi üçün.
11. **Git ilə işləmək:** `add` nəyi saxlayacağımı seçir, `commit` dəyişikliyi lokal yadda saxlayır, `push` onu GitHub-a göndərir. `.gitignore` ilə böyük data fayllarının repoya düşməsinin qarşısını aldım.
12. **Windows/PowerShell xüsusiyyətləri:** `Get-Content` kodlaşdırmanı təxmin edir və UTF-8 faylda hərfləri pozur (`-Encoding utf8` ilə düzəldi); uzun Python əmrini dırnaqla yazmaq əvəzinə faylda saxlamaq daha etibarlıdır.
13. **Hesabatı rəqəmlə yazmaq:** hər iddianı öz ölçdüyüm rəqəmlə dəstəkləməyi və tapşırığın dediyi hər bəndi (a, b, c) ayrıca yoxlamağı öyrəndim.
