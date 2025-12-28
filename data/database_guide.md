# Database & SQL Interview Guide

## 1. Normalization (Normalizasyon)

Veritabanı tasarımında veri tekrarını azaltmak ve tutarlılığı artırmak için kullanılan süreçtir.

### Normal Formlar

| Form | Kural | Örnek Problem |
|------|-------|---------------|
| **1NF** | Atomik değerler, tekrarlayan grup yok | Bir hücrede birden fazla telefon numarası |
| **2NF** | 1NF + Kısmi bağımlılık yok | Composite key'in bir kısmına bağımlılık |
| **3NF** | 2NF + Transitive bağımlılık yok | Non-key → Non-key bağımlılık |
| **BCNF** | Her determinant candidate key olmalı | 3NF'in güçlendirilmiş hali |

### Denormalization
- Performans için kasıtlı olarak redundancy ekleme
- Read-heavy sistemlerde (Data Warehouse) tercih edilir
- Trade-off: Okuma hızı vs Yazma karmaşıklığı

## 2. Indexing (İndeksleme)

### Index Türleri

**Clustered Index:**
- Veriyi fiziksel olarak sıralar
- Tablo başına sadece 1 tane
- Primary Key otomatik olarak clustered index oluşturur

**Non-Clustered Index:**
- Ayrı bir yapıda pointer'lar tutar
- Tablo başına birden fazla olabilir
- Lookup gerektirdiği için biraz daha yavaş

### Index Ne Zaman Kullanılmalı?
✅ WHERE, JOIN, ORDER BY'da sık kullanılan kolonlar
✅ Yüksek kardinalite (çok sayıda unique değer)
❌ Sık güncellenen kolonlar (INSERT/UPDATE overhead)
❌ Düşük kardinalite (boolean gibi)

## 3. ACID Prensipleri

| Prensip | Açıklama |
|---------|----------|
| **Atomicity** | Transaction ya tamamen başarılı ya da hiç |
| **Consistency** | Veri her zaman tutarlı durumda |
| **Isolation** | Eşzamanlı transaction'lar birbirini etkilemez |
| **Durability** | Commit edilen veri kalıcıdır |

## 4. SQL Sorgu Optimizasyonu

### Kötü Pratikler
```sql
-- ❌ SELECT * kullanma
SELECT * FROM users;

-- ❌ WHERE'de fonksiyon kullanma (index'i bypass eder)
SELECT * FROM orders WHERE YEAR(created_at) = 2024;

-- ❌ LIKE '%text' (index kullanamaz)
SELECT * FROM products WHERE name LIKE '%phone';
```

### İyi Pratikler
```sql
-- ✅ Sadece gerekli kolonları seç
SELECT id, name, email FROM users;

-- ✅ Tarih aralığı kullan
SELECT * FROM orders 
WHERE created_at >= '2024-01-01' AND created_at < '2025-01-01';

-- ✅ EXPLAIN ile sorgu planını analiz et
EXPLAIN ANALYZE SELECT * FROM users WHERE email = 'test@test.com';
```

## 5. JOIN Türleri

```
┌─────────┐     ┌─────────┐
│  Table A │     │ Table B │
└─────────┘     └─────────┘

INNER JOIN: Sadece eşleşenler
LEFT JOIN: A'nın tamamı + eşleşen B
RIGHT JOIN: B'nin tamamı + eşleşen A
FULL OUTER JOIN: Her iki tablonun tamamı
CROSS JOIN: Kartezyen çarpım (A × B)
```

## 6. Transaction Isolation Levels

| Level | Dirty Read | Non-Repeatable Read | Phantom Read |
|-------|------------|---------------------|--------------|
| READ UNCOMMITTED | ✓ | ✓ | ✓ |
| READ COMMITTED | ✗ | ✓ | ✓ |
| REPEATABLE READ | ✗ | ✗ | ✓ |
| SERIALIZABLE | ✗ | ✗ | ✗ |

## 7. Sık Sorulan Mülakat Soruları

**S: Primary Key vs Unique Key farkı nedir?**
C: PK null olamaz ve tablo başına 1 tane, UK null olabilir ve birden fazla olabilir.

**S: DELETE vs TRUNCATE vs DROP farkı?**
C: DELETE satır siler (WHERE ile), TRUNCATE tüm veriyi siler (rollback yok), DROP tabloyu tamamen kaldırır.

**S: View nedir ve neden kullanılır?**
C: Sanal tablo; karmaşık sorguları basitleştirir, güvenlik sağlar, veri soyutlaması yapar.

**S: Stored Procedure vs Function farkı?**
C: SP birden fazla değer döndürebilir, DML yapabilir. Function tek değer döndürür, SELECT içinde kullanılabilir.
