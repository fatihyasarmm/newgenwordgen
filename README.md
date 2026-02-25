# New Generation Wordlist Generator v2.0

## Temel Özellikler

### Gelişmiş Dönüşümler
- **Leetspeak Varyasyonları**: Çoklu karakter ikamesi (a→4/@, e→3, i→1/!, o→0, s→5/$, t→7)
- **Case Mutasyonları**: lowercase, UPPERCASE, Capitalize, Title Case, aLtErNaTiNg, camelCase, PascalCase, snake_case, kebab-case
- **Zamansal Kalıplar**: Yıl kombinasyonları (2020-2026) ve kısa formları
- **Sayısal Diziler**: Yaygın sayı kalıpları (123, 321, 777, 007, vb.)
- **Özel Karakterler**: Sembol kombinasyonları (!, @, #, $, *, ?, vb.)
- **Türkçe Karakter Desteği**: Türkçe karakterlerin İngilizce eşdeğerlerine otomatik dönüşümü

### Teknik Özellikler
- Paralel işleme için çoklu thread desteği
- HTTP/HTTPS proxy yapılandırması
- Rastgele user-agent rotasyonu
- Otomatik hız sınırlama
- Kapsamlı JSON ve metin raporlama
- Yapılandırılabilir kazıma derinliği
- Hata işleme ve loglama sistemi

### Kurulum Adımları

```bash
# Repository'yi klonlayın
git clone <repository-url>
cd "wordlist generator"

# Gerekli bağımlılıkları yükleyin
pip install -r requirements.txt
```
### Bağımlılıklar
- requests
- beautifulsoup4
- tldextract

## Kullanım

### Mod 1: Manuel Kelime Girişi

Kullanıcı tarafından sağlanan anahtar kelimelerden wordlist oluşturun:

```bash
python worldist.py -m "phoenix,quantum,matrix" -c 2000
```

### Mod 2: Web Kazıma

Hedef web sitelerini kazıyarak wordlist oluşturun:

```bash
# Tek URL
python worldist.py -u https://example.com -c 5000

# Birden fazla URL
python worldist.py -u https://example.com https://target.com -c 5000 -d 2

# Proxy kullanarak
python worldist.py -u https://example.com -p http://127.0.0.1:8080 -d 2

# Tüm çıkarılan verileri kaydet
python worldist.py -u https://example.com --save-all
```

### Mod 3: İnteraktif Mod

Etkileşimli istemler için parametresiz çalıştırın:

```bash
python worldist.py
```

## Komut Satırı Parametreleri

| Parametre | Açıklama | Örnek |
|-----------|----------|-------|
| `-m, --manual` | Manuel kelime girişi (virgülle ayrılmış) | `-m "kelime1,kelime2,kelime3"` |
| `-u, --urls` | Kazıma için hedef URL'ler | `-u https://example.com` |
| `-c, --count` | Üretilecek kelime sayısı (varsayılan: 1000) | `-c 5000` |
| `-d, --depth` | Kazıma derinlik seviyesi (varsayılan: 1) | `-d 3` |
| `-p, --proxy` | HTTP proxy sunucu adresi | `-p http://127.0.0.1:8080` |
| `-o, --output` | Çıktı dosya adı (varsayılan: wordlist.txt) | `-o ozel.txt` |
| `--no-leet` | Leetspeak dönüşümlerini devre dışı bırak | `--no-leet` |
| `--save-all` | Tüm çıkarılan verileri dosyalara kaydet | `--save-all` |

## Çıktı Dosyaları

- **wordlist.txt** - Tüm varyasyonları içeren ana wordlist
- **report.json** - İstatistiklerle birlikte kapsamlı JSON raporu
- 
## Kullanım Senaryoları

### Senaryo 1: Kurumsal Şifre Denetimi

Şirket adı ve varyasyonlarına dayalı hedefli wordlist oluşturun:

```bash
python worldist.py -m "acme,acmecorp,acmeinc" -c 3000 -o acme_wordlist.txt
```

### Senaryo 2: Açık Web Sitesinden OSINT

Hedef şirket web sitesinden istihbarat çıkarın ve wordlist oluşturun:

```bash
python worldist.py -u https://hedef-sirket.com -d 2 --save-all
```

### Senaryo 3: Anonim Keşif

Derin analiz ile proxy üzerinden scraping gerçekleştirin:

```bash
python worldist.py -u https://hedef.com -p http://proxy:8080 -d 3 -c 10000
```
## Yasal Sorumluluk Reddi

Bu araç kesinlikle eğitim amaçlı ve yetkili penetrasyon testi çalışmaları için geliştirilmiştir. Kullanıcılar, bu yazılımı kullanırken gerçekleştirdikleri tüm eylemlerden yalnızca kendileri sorumludur. Bilgisayar sistemlerine yetkisiz erişim yasadışıdır. Güvenlik değerlendirmelerini gerçekleştirmeden önce her zaman açık izne sahip olduğunuzdan emin olun.

## Performans Optimizasyonu

Araç birkaç optimizasyon tekniği uygular:
- Verimli bellek kullanımı için set tabanlı tekil veri çıkarma
- Wordlist şişmesini sınırlamak için seçici dönüşüm uygulaması
- Yapılandırılabilir kelime sayısı limitleri
- Sosyal medya ve ilgisiz URL'lerin akıllı filtrelenmesi
- Ağ tıkanıklığını önlemek için hız sınırlama

## Katkıda Bulunma

Katkılar memnuniyetle karşılanır. Lütfen şu yönergeleri izleyin:
- Yeniden üretilebilir adımlarla detaylı hata raporları gönderin
- Yeni özellikler için net dokümantasyon sağlayın
- Mevcut kod stili ve kurallarına uyun
- Pull request göndermeden önce kapsamlı test yapın

**Özellikler** 
- Gelişmiş web kazıma motoru
- Çoklu kaynak veri çıkarma
- Kapsamlı dönüşüm algoritmaları
- Geliştirilmiş raporlama yetenekleri
- Proxy ve user-agent rotasyonu

---

**Not**: Bu araç yalnızca profesyonel güvenlik testleri için tasarlanmıştır. Bu yazılımın kötü niyetli amaçlarla kötüye kullanılması kesinlikle yasaktır ve yasal sonuçlara yol açabilir.

