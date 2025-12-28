# Python Teknik Mülakat Rehberi

## 1. Temel Veri Tipleri

### Sayılar (Numbers)
```python
# Integer (Tam sayı)
x = 10
# Float (Ondalıklı sayı)
y = 3.14
# Complex (Karmaşık sayı)
z = 2 + 3j
```

### String (Metin)
```python
s = "Merhaba Dünya"
s.upper()      # "MERHABA DÜNYA"
s.lower()      # "merhaba dünya"
s.split()      # ["Merhaba", "Dünya"]
s.replace("a", "e")  # "Merhebe Dünye"
len(s)         # 13
```

### Liste (List)
Sıralı, değiştirilebilir koleksiyon.
```python
liste = [1, 2, 3, 4, 5]
liste.append(6)      # Sona ekle
liste.insert(0, 0)   # İndekse ekle
liste.pop()          # Son elemanı çıkar
liste.remove(3)      # Değere göre sil
liste[0]             # İlk eleman
liste[-1]            # Son eleman
liste[1:3]           # Dilimleme [2, 3]
```

### Tuple
Sıralı, DEĞİŞTİRİLEMEZ koleksiyon.
```python
t = (1, 2, 3)
# t[0] = 10  # HATA! Tuple değiştirilemez
```

### Dictionary (Sözlük)
Anahtar-değer çiftleri.
```python
d = {"ad": "Ali", "yas": 25}
d["ad"]              # "Ali"
d.get("yas")         # 25
d.keys()             # dict_keys(['ad', 'yas'])
d.values()           # dict_values(['Ali', 25])
d.items()            # dict_items([('ad', 'Ali'), ('yas', 25)])
```

### Set (Küme)
Benzersiz elemanlar, sırasız.
```python
s = {1, 2, 3, 3, 3}  # {1, 2, 3}
s.add(4)
s.remove(1)
s1 | s2  # Birleşim
s1 & s2  # Kesişim
s1 - s2  # Fark
```

## 2. Fonksiyonlar

### Temel Fonksiyon
```python
def toplam(a, b):
    """İki sayıyı toplar."""
    return a + b

# Varsayılan parametre
def selamla(isim="Dünya"):
    return f"Merhaba {isim}!"

# *args ve **kwargs
def fonk(*args, **kwargs):
    print(args)    # Tuple
    print(kwargs)  # Dictionary
```

### Lambda (Anonim Fonksiyon)
```python
kare = lambda x: x ** 2
kare(5)  # 25

# map, filter, reduce ile
sayilar = [1, 2, 3, 4, 5]
kareler = list(map(lambda x: x**2, sayilar))  # [1, 4, 9, 16, 25]
ciftler = list(filter(lambda x: x%2 == 0, sayilar))  # [2, 4]
```

## 3. Decorator (Dekoratör)

Decorator, bir fonksiyonu başka bir fonksiyonla saran yapıdır.

```python
def zamanlayici(func):
    import time
    def wrapper(*args, **kwargs):
        baslangic = time.time()
        sonuc = func(*args, **kwargs)
        bitis = time.time()
        print(f"{func.__name__} {bitis - baslangic:.4f} saniye sürdü")
        return sonuc
    return wrapper

@zamanlayici
def yavas_fonksiyon():
    import time
    time.sleep(1)
    return "Bitti!"

yavas_fonksiyon()  # "yavas_fonksiyon 1.0012 saniye sürdü"
```

### Yaygın Decorator'lar
```python
@staticmethod      # Sınıf örneği gerektirmez
@classmethod       # cls parametresi alır
@property          # Getter olarak kullanılır
@functools.lru_cache  # Sonuçları önbellekler
```

## 4. OOP (Nesne Yönelimli Programlama)

### Sınıf Tanımlama
```python
class Araba:
    # Sınıf değişkeni
    tekerlek_sayisi = 4
    
    def __init__(self, marka, model):
        # Örnek değişkenleri
        self.marka = marka
        self.model = model
        self._hiz = 0  # Protected (konvansiyon)
    
    def hizlan(self, miktar):
        self._hiz += miktar
    
    @property
    def hiz(self):
        return self._hiz
    
    def __str__(self):
        return f"{self.marka} {self.model}"
    
    def __repr__(self):
        return f"Araba('{self.marka}', '{self.model}')"
```

### Kalıtım (Inheritance)
```python
class ElektrikliAraba(Araba):
    def __init__(self, marka, model, batarya):
        super().__init__(marka, model)
        self.batarya = batarya
    
    def sarj_et(self):
        print("Şarj ediliyor...")
```

### Soyut Sınıf (Abstract Class)
```python
from abc import ABC, abstractmethod

class Sekil(ABC):
    @abstractmethod
    def alan(self):
        pass

class Dikdortgen(Sekil):
    def __init__(self, en, boy):
        self.en = en
        self.boy = boy
    
    def alan(self):
        return self.en * self.boy
```

## 5. Hata Yönetimi (Exception Handling)

```python
try:
    sonuc = 10 / 0
except ZeroDivisionError as e:
    print(f"Sıfıra bölme hatası: {e}")
except Exception as e:
    print(f"Genel hata: {e}")
else:
    print("Hata olmadı")
finally:
    print("Her zaman çalışır")

# Özel hata oluşturma
class OzelHata(Exception):
    pass

raise OzelHata("Özel hata mesajı")
```

## 6. Generator (Üreteç)

Memory-efficient iterasyon için kullanılır.

```python
def sayilar(n):
    i = 0
    while i < n:
        yield i
        i += 1

# Kullanım
for sayi in sayilar(5):
    print(sayi)  # 0, 1, 2, 3, 4

# Generator expression
kareler = (x**2 for x in range(10))
```

## 7. Context Manager

Kaynak yönetimi için kullanılır (dosya, veritabanı bağlantısı vb.)

```python
# with ifadesi
with open("dosya.txt", "r") as f:
    icerik = f.read()
# Dosya otomatik kapanır

# Özel context manager
class DosyaYonetici:
    def __init__(self, dosya_adi):
        self.dosya_adi = dosya_adi
    
    def __enter__(self):
        self.dosya = open(self.dosya_adi, 'r')
        return self.dosya
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.dosya.close()
```

## 8. Asenkron Programlama (Async/Await)

```python
import asyncio

async def veri_getir(url):
    print(f"Veri getiriliyor: {url}")
    await asyncio.sleep(1)  # Simüle edilmiş I/O
    return f"Veri: {url}"

async def main():
    # Paralel çalıştırma
    sonuclar = await asyncio.gather(
        veri_getir("url1"),
        veri_getir("url2"),
        veri_getir("url3")
    )
    return sonuclar

asyncio.run(main())
```

## 9. Mülakat Soruları

### S: Python'da list ve tuple arasındaki fark nedir?
**C:** List değiştirilebilir (mutable), tuple değiştirilemez (immutable). Tuple daha hızlı ve daha az bellek kullanır. Dictionary key'i olarak kullanılabilir.

### S: GIL (Global Interpreter Lock) nedir?
**C:** CPython'da aynı anda sadece bir thread'in Python bytecode çalıştırmasını sağlayan mutex. CPU-bound işlemler için multiprocessing tercih edilir.

### S: shallow copy vs deep copy farkı nedir?
```python
import copy
a = [[1, 2], [3, 4]]
b = copy.copy(a)      # Shallow: iç listeler aynı
c = copy.deepcopy(a)  # Deep: tamamen bağımsız kopya
```

### S: @staticmethod ve @classmethod farkı nedir?
**C:** 
- `@staticmethod`: Sınıfa veya örneğe erişim yok, bağımsız fonksiyon gibi
- `@classmethod`: `cls` parametresi alır, sınıf değişkenlerine erişebilir

### S: __init__ ve __new__ farkı nedir?
**C:** 
- `__new__`: Örneği oluşturur (constructor)
- `__init__`: Örneği başlatır (initializer)
