# REST API Design Interview Guide

## 1. REST Nedir?

REST (Representational State Transfer), web servisleri için bir mimari stildir. HTTP protokolünü kullanarak kaynaklara (resources) erişim sağlar.

### REST Prensipleri
1. **Client-Server Ayrımı**: UI ve veri depolama ayrı
2. **Stateless**: Her istek bağımsız, sunucu oturum tutmaz
3. **Cacheable**: Yanıtlar önbelleğe alınabilir
4. **Uniform Interface**: Tutarlı arayüz
5. **Layered System**: Katmanlı mimari
6. **Code on Demand (Opsiyonel)**: Kod indirme

## 2. HTTP Metodları

| Metod | Amaç | Idempotent | Safe |
|-------|------|------------|------|
| GET | Kaynak oku | ✓ | ✓ |
| POST | Yeni kaynak oluştur | ✗ | ✗ |
| PUT | Kaynağı tamamen güncelle | ✓ | ✗ |
| PATCH | Kaynağı kısmen güncelle | ✗ | ✗ |
| DELETE | Kaynağı sil | ✓ | ✗ |

**Idempotent**: Aynı isteği birden fazla yapmanın sonucu değiştirmemesi

## 3. HTTP Status Codes

### Success (2xx)
- `200 OK` - Başarılı
- `201 Created` - Kaynak oluşturuldu
- `204 No Content` - Başarılı ama içerik yok

### Client Error (4xx)
- `400 Bad Request` - Geçersiz istek
- `401 Unauthorized` - Authentication gerekli
- `403 Forbidden` - Yetkisiz erişim
- `404 Not Found` - Kaynak bulunamadı
- `409 Conflict` - Çakışma (duplicate vb.)
- `422 Unprocessable Entity` - Validation hatası

### Server Error (5xx)
- `500 Internal Server Error` - Sunucu hatası
- `503 Service Unavailable` - Servis kullanılamıyor

## 4. API Tasarım Best Practices

### URI Tasarımı
```
✅ İyi Örnekler:
GET    /api/v1/users           # Tüm kullanıcılar
GET    /api/v1/users/123       # Tek kullanıcı
POST   /api/v1/users           # Yeni kullanıcı
PUT    /api/v1/users/123       # Kullanıcı güncelle
DELETE /api/v1/users/123       # Kullanıcı sil
GET    /api/v1/users/123/orders # İlişkili kaynaklar

❌ Kötü Örnekler:
GET /api/getUser?id=123        # Fiil kullanma
POST /api/deleteUser/123       # Yanlış metod
GET /api/user                  # Tekil değil çoğul
```

### Versiyonlama
```
URI Versioning:      /api/v1/users
Header Versioning:   Accept: application/vnd.api.v1+json
Query Parameter:     /api/users?version=1
```

### Pagination
```json
GET /api/users?page=2&limit=20

{
  "data": [...],
  "pagination": {
    "page": 2,
    "limit": 20,
    "total": 150,
    "totalPages": 8
  }
}
```

### Filtering & Sorting
```
GET /api/products?category=electronics&price_min=100
GET /api/products?sort=-created_at,name
```

## 5. Error Handling

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Validation failed",
    "details": [
      {
        "field": "email",
        "message": "Invalid email format"
      }
    ]
  }
}
```

## 6. Authentication & Security

### Authentication Yöntemleri
- **API Key**: Basit, header'da gönderilir
- **OAuth 2.0**: Token tabanlı, scope desteği
- **JWT**: Stateless, payload içerir

### Security Best Practices
1. Her zaman HTTPS kullan
2. Rate limiting uygula
3. Input validation yap
4. CORS politikası belirle
5. Sensitive data'yı lograma

## 7. HATEOAS

Hypermedia as the Engine of Application State - API yanıtlarında ilgili bağlantıları döndürme:

```json
{
  "id": 123,
  "name": "John",
  "_links": {
    "self": "/api/users/123",
    "orders": "/api/users/123/orders",
    "avatar": "/api/users/123/avatar"
  }
}
```

## 8. Sık Sorulan Mülakat Soruları

**S: REST vs SOAP farkı nedir?**
C: REST hafif, JSON kullanır, HTTP metodlarıyla çalışır. SOAP ağır, XML tabanlı, WSDL ile tanımlanır.

**S: PUT vs PATCH farkı?**
C: PUT kaynağın tamamını değiştirir (idempotent), PATCH sadece belirli alanları günceller.

**S: Stateless ne demek?**
C: Sunucu istemci durumunu saklamaz, her istek tüm gerekli bilgiyi içermelidir.

**S: Rate Limiting nasıl uygulanır?**
C: Token bucket, sliding window algoritmaları kullanılır. X-RateLimit-* header'ları ile bilgi verilir.
