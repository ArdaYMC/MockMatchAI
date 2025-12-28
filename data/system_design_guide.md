# System Design Interview Guide

## 1. Temel Kavramlar

### Scalability (Ölçeklenebilirlik)
- **Vertical Scaling (Dikey Ölçekleme):** Sunucunun gücünü artırmak (daha fazla RAM, CPU). Limiti vardır ve tek hata noktası (SPOF) oluşturabilir.
- **Horizontal Scaling (Yatay Ölçekleme):** Daha fazla sunucu eklemek. Dağıtık sistemlerin temelidir. Load balancer gerektirir.

### Load Balancing (Yük Dengeleme)
Trafiği sunucular arasında dağıtan mekanizmadır.
- **Layer 4 (Transport):** IP ve Port bazlı yönlendirme (daha hızlı).
- **Layer 7 (Application):** HTTP başlıkları ve içerik bazlı yönlendirme (daha akıllı).
- Algoritmalar: Round Robin, Least Connections, IP Hash.

### Database Scaling
- **Replication (Çoğaltma):** Master-Slave mimarisi. Master yazar, Slave okur. Okuma performansını artırır.
- **Sharding (Parçalama):** Veriyi mantıksal parçalara bölüp farklı sunucularda tutmak (örn. UserID % 10). Yazma performansını artırır ama sorguları karmaşıklaştırır.
- **CAP Teoremi:** Bir dağıtık sistemde aynı anda sadece ikisi sağlanabilir:
  - **Consistency (Tutarlılık):** Her okuma en son yazılanı görür.
  - **Availability (Erişilebilirlik):** Her istek hata almadan yanıt döner.
  - **Partition Tolerance (Bölünme Toleransı):** Ağ kopukluğunda sistem çalışmaya devam eder.

## 2. Yaygın Bileşenler

### Caching (Önbellekleme)
- **CDN (Content Delivery Network):** Statik içerikleri (resim, CSS, JS) kullanıcıya yakın sunucularda tutar.
- **Dumb Cache:** Cache'de yoksa veritabanına sor, sonucu cache'e yaz (Lazy Loading).
- **Write-Through:** Hem cache'e hem veritabanına aynı anda yaz.
- Teknolojiler: Redis, Memcached.

### Message Queues (Mesaj Kuyrukları)
Sistemleri birbirinden ayırmak (decoupling) ve asenkron işlem yapmak için kullanılır.
- Producer mesajı atar, Consumer müsait olduğunda işler.
- Teknolojiler: RabbitMQ, Kafka, AWS SQS.

### Microservices
Tek monolith yerine, her biri tek iş yapan küçük servisler.
- Avantajlar: Bağımsız deploy, farklı teknolojiler, hata izolasyonu.
- Dezavantajlar: Karmaşık iletişim, veri tutarlılığı zorluğu, distributed tracing ihtiyacı.

## 3. Sistem Tasarımı Adımları

1. **Gereksinimleri Anla:**
   - Fonksiyonel: Ne yapacak? (örn. Tweet atma, Timeline görme)
   - Fonksiyonel Olmayan: Ne kadar hızlı? Kaç kullanıcı? (Latency, Reliability, Consistency)

2. **Kapasite Tahmini (Back-of-the-envelope estimation):**
   - DAU (Daily Active Users): 100M
   - Her kullanıcı günde 5 okuma, 1 yazma yapsa...
   - Depolama ihtiyacı 5 yıl için ne kadar?

3. **High-Level Design (Yüksek Seviye Tasarım):**
   - İstemci -> Load Balancer -> Web Server -> Veritabanı
   - Çizim yapın ve veri akışını gösterin.

4. **Detaylı Tasarım ve Darboğazlar:**
   - "Veritabanı yavaşlarsa ne yaparız?" -> Cache ekle.
   - "Tek sunucu yetmezse?" -> Load Balancer ve Auto-scaling group.
   - "Resimler çok yer kaplıyor?" -> Object Storage (S3) + CDN.

## 4. Örnek Senaryo: Twitter Tasarımı

- **Tweet Atma:**
  - Yazma işlemi: User -> LB -> Service -> DB (Sharded by UserID).
  - Fan-out: Takipçilerin timeline cache'ini güncelle (Redis).

- **Timeline Okuma:**
  - Okuma işlemi: User -> LB -> Service -> Redis (Hazır liste).
  - Cache miss durumunda DB'den son tweetleri çek ve birleştir.
