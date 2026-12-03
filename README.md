# Ruhumuzun Heykelini Dikerken v1.0
İki orijinal PDF'yi proje köküne koyun. PowerShell:
```
py -m pip install -r requirements.txt
py scripts/import_rhd.py
npm install
npm run build
npm run check
npm run preview
```
367 PDF sayfası, 33 yazı, 2 takdim, 10 alt başlık, 2 indeks. Ham metin SQLite içinde korunur. Kavramlar başlık temellidir. Alt başlıklar ana metin içinde kalır. Otomatik metin biçimi ve dipnotlar elle kontrol gerektirebilir. Python statik üretici ve Pagefind kullanılır; Astro gerekmez. Yayın izni olmadan npm run deploy çalıştırmayın. PDF, veritabanı ve dist git dışında tutulur.
