# VulnLab

⚠️ **SADECE EĞİTİM AMAÇLIDIR.** Bu repo, kasıtlı olarak güvenlik açığı (SQL Injection,
Reflected XSS) içeren bir demo web uygulaması ve bu açıkları tespit eden bir
tarayıcı script'i içerir. Uygulama **yalnızca `127.0.0.1` üzerinde** çalışacak
şekilde sabitlenmiştir ve **hiçbir zaman** internete veya bir ağa açılmamalıdır.
Tarayıcı script'i de yalnızca `localhost`/`127.0.0.1` hedeflerine karşı
çalışmayı kabul eder; başka bir host verilirse çalışmayı reddeder.

Bu proje, web güvenlik açıklarının nasıl oluştuğunu, nasıl tespit edildiğini ve
nasıl önlendiğini (parametreli sorgular, output escaping) göstermek için
hazırlanmıştır.

## İçerik

- `app/app.py` — Flask ile yazılmış, bilinçli olarak güvensiz demo uygulama:
  - `/login`: string-concatenation ile kurulmuş SQL sorgusu → **SQL Injection** (login bypass)
  - `/search`: escape edilmeden basılan kullanıcı girdisi → **Reflected XSS**
- `scanner/scanner.py` — Bu iki açığı otomatik test eden, yalnızca localhost'a karşı çalışan basit bir tarayıcı.

## Kurulum ve Çalıştırma

```bash
git clone https://github.com/GRoWNLie/VulnLab.git
cd VulnLab
pip install -r requirements.txt

# Terminal 1: demo uygulamayı başlat
python app/app.py

# Terminal 2: tarayıcıyı çalıştır
python scanner/scanner.py
```

## Manuel Test

- SQL Injection: `/login` sayfasında username alanına `' OR '1'='1` yazıp herhangi bir şifre girerek giriş yapmayı deneyin.
- XSS: `/search?q=<script>alert(1)</script>` adresini ziyaret edin.

## Bu Açıklar Nasıl Düzeltilir?

| Açık | Sebep | Düzeltme |
|---|---|---|
| SQL Injection | Kullanıcı girdisi f-string ile SQL sorgusuna ekleniyor | Parametreli sorgu: `cur.execute("... WHERE username=?", (username,))` |
| Reflected XSS | Kullanıcı girdisi escape edilmeden HTML'e basılıyor | Jinja2 `render_template` (auto-escape) veya `markupsafe.escape()` kullanmak |

`app.py` içinde her iki açığın yanına da doğru yaklaşım yorum olarak eklenmiştir.

## Sorumluluk Reddi

Bu araçlar yalnızca kendi kontrolünüzdeki, izole/localhost ortamlarda eğitim
amaçlı kullanılmak üzere tasarlanmıştır. İzniniz olmayan sistemlere karşı
güvenlik testi yapmak yasa dışıdır.

## Lisans

MIT
