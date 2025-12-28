# Software Testing Interview Guide

## 1. Test Türleri

### Test Piramidi
```
         ┌─────┐
         │ E2E │  (Az, Yavaş, Pahalı)
        ┌┴─────┴┐
        │  Int. │  Integration Tests
       ┌┴───────┴┐
       │  Unit   │  (Çok, Hızlı, Ucuz)
       └─────────┘
```

## 2. Unit Testing (Birim Testi)

En küçük kod birimlerini (fonksiyon, metod, sınıf) izole olarak test etme.

### Özellikler
- Hızlı çalışır
- Bağımlılıklar mock'lanır
- Tek bir şeyi test eder

### AAA Pattern
```python
def test_calculate_total():
    # Arrange (Hazırla)
    cart = ShoppingCart()
    cart.add_item(Product("Book", 50))
    cart.add_item(Product("Pen", 10))
    
    # Act (Uygula)
    total = cart.calculate_total()
    
    # Assert (Doğrula)
    assert total == 60
```

### Best Practices
✅ Test başına tek bir assertion (mümkünse)
✅ Açıklayıcı test isimleri
✅ Edge case'leri test et
✅ Deterministic olmalı (her zaman aynı sonuç)
❌ Private metodları direkt test etme
❌ Dış servislerle gerçek bağlantı kurma

## 3. Integration Testing (Entegrasyon Testi)

Birden fazla bileşenin birlikte çalışmasını test eder.

### Yaklaşımlar
| Yaklaşım | Açıklama |
|----------|----------|
| **Top-Down** | Üst modüllerden başla, alt modüller için stub kullan |
| **Bottom-Up** | Alt modüllerden başla, üst modüller için driver kullan |
| **Big Bang** | Tüm modülleri aynı anda entegre et (riskli) |
| **Sandwich** | Top-down + Bottom-up kombinasyonu |

### Ne Test Edilir?
- API endpoint'leri
- Veritabanı işlemleri
- Servisler arası iletişim
- Message queue'lar

## 4. E2E Testing (Uçtan Uca Test)

Gerçek kullanıcı senaryolarını tüm sistem üzerinde test eder.

### Araçlar
- **Selenium**: Web automation
- **Cypress**: Modern web testing
- **Playwright**: Cross-browser testing
- **Appium**: Mobile testing

## 5. Mocking & Stubbing

### Mock
Beklenen çağrıları doğrular:
```python
mock_service = Mock()
mock_service.get_user.return_value = {"id": 1, "name": "John"}

# Sonra doğrula
mock_service.get_user.assert_called_once_with(1)
```

### Stub
Sabit değer döndürür, doğrulama yapmaz:
```python
def fake_get_user(id):
    return {"id": id, "name": "Test User"}
```

### Fark
| Mock | Stub |
|------|------|
| Davranışı doğrular | Sadece değer döndürür |
| Çağrı sayısını kontrol eder | Daha basit |

## 6. Test-Driven Development (TDD)

### Red-Green-Refactor Döngüsü
1. **Red**: Başarısız test yaz
2. **Green**: Testi geçecek minimum kodu yaz
3. **Refactor**: Kodu temizle

### Avantajlar
- Daha iyi tasarım
- Yüksek test coverage
- Dokumentasyon görevi görür

## 7. Code Coverage

Testlerin kodun ne kadarını kapsadığını ölçer.

### Metrikler
- **Line Coverage**: Çalıştırılan satır yüzdesi
- **Branch Coverage**: Tüm if/else dalları
- **Function Coverage**: Çağrılan fonksiyon yüzdesi

### Dikkat!
- %100 coverage = %100 kalite DEĞİL
- Anlamlı testler coverage'dan önemli

## 8. Sık Sorulan Mülakat Soruları

**S: Unit Test vs Integration Test farkı?**
C: Unit test tek bir birimi izole test eder (mock kullanır), integration test birden fazla bileşenin birlikte çalışmasını gerçek bağımlılıklarla test eder.

**S: Mock vs Stub farkı?**
C: Mock çağrıları doğrular (verification), Stub sadece sahte veri döndürür (substitution).

**S: TDD'nin faydaları nelerdir?**
C: Daha iyi tasarım, erken hata tespiti, canlı dokümantasyon, refactoring güvencesi.

**S: Flaky test nedir?**
C: Bazen geçen bazen kalan test. Nedenleri: race condition, dış bağımlılık, sıra bağımlılığı.

**S: Test coverage ne kadar olmalı?**
C: %70-80 genelde yeterli. Kritik business logic %100'e yakın olmalı. Metrikten ziyade test kalitesi önemli.
