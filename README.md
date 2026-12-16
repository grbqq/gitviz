# gitviz

**Bir git deposunun commit geçmişini terminalde grafikle.**

Commit'leri şeritli (lane) bir grafik olarak çizer; merge'leri `◆`, normal
commit'leri `●` ile gösterir, dalları `│` çizgileriyle takip eder. Yanında
kısa bir özet: toplam commit, tarih aralığı, katkıcılar ve son 14 günün
etkinlik sparkline'ı.

Sıfır bağımlılık — sadece Python standart kütüphanesi ve `git`.

## Kurulum

```bash
pip install .
# veya kurmadan:
python3 -m gitviz --help
```

## Kullanım

```bash
# bulunduğun depoda son 30 commit
gitviz

# başka bir depo, son 50 commit
gitviz --repo ~/projelerim/simplekv --limit 50

# tüm dallar
gitviz --all

# yalnızca bir yazar
gitviz --author Naim

# JSON çıktı
gitviz --repo . --json
```

### Örnek çıktı

```
◆ │  68d5b75  2026-12-16  Naim          merge: feature
● │  0484471  2026-12-16  Naim          main: düzeltme
│ ●  25ce87b  2026-12-16  Naim          feature: yeni dosya
●    f8dc25d  2026-12-16  Naim          ikinci commit
●    0ea0e83  2026-12-16  Naim          ilk commit

toplam 5 commit · 2026-12-16 → 2026-12-16
katkıcılar: Naim (5)
son 14 gün: ▁▁▁▁▁▁▁▁▁▁▁▁▁█  (en yoğun gün: 5 commit)
```

## Nasıl çalışır

- `git log --format=...` ile commit'ler okunur (hash, ebeveynler, yazar,
  tarih, konu). Alan ayırıcı `\x1f`, kayıt ayırıcı `\x1e` — konu içindeki
  virgül/boşluk ayrıştırmayı bozmaz.
- **Şerit düzeni**: commit'ler yeniden eskiye taranır. Her commit, onu
  bekleyen bir şeride yerleşir; ilk ebeveyn aynı şeritten devam eder, ek
  ebeveynler (merge) yeni şerit açar. Bir commit'e bekleyen birden fazla
  şerit varsa o satırda kapanır.
- **İstatistik**: katkıcı sayıları, günlük dağılım, son 14 günün etkinlik
  grafiği (`▁▂▃▄▅▆▇█`).

## Test

```bash
python3 -m unittest discover -s tests -t . -v
```

23 test: git log ayrıştırma (normal/root/merge/bozuk kayıt), gerçek geçici
depo üzerinden toplama (limit, yazar filtresi, depo değilse hata), şerit
düzeni (lineer geçmiş, merge, paralel uçlar), render ve istatistikler.

## Sınırlar

- Kısa hash (7 karakter) ve özet grafik; `git log --graph`'ın birebir
  alternatifi değil.
- Renk yalnızca terminalde (TTY) açılır; `--no-color` ile kapatılır.
- Çok büyük geçmişlerde (on binlerce commit) tüm liste belleğe alınır;
  `--limit` kullanın.
- `--limit` nedeniyle üstte kalan ebeveynler grafikte "kapanmamış" görünebilir.

## Lisans

MIT — [LICENSE](LICENSE)
