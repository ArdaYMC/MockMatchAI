# Cloud Architecture Interview Guide (AWS Focus)

## 1. AWS Well-Architected Framework

AWS'in bulut mimarisi için 6 temel sütunu:

| Sütun | Odak Alanı |
|-------|------------|
| **Operational Excellence** | Monitoring, sürekli iyileştirme |
| **Security** | Veri koruma, kimlik yönetimi |
| **Reliability** | Disaster recovery, fault tolerance |
| **Performance Efficiency** | Doğru kaynak seçimi, ölçekleme |
| **Cost Optimization** | Gereksiz maliyetlerden kaçınma |
| **Sustainability** | Çevresel etki minimizasyonu |

## 2. High Availability & Fault Tolerance

### Availability Zones (AZ)
- Aynı region içindeki izole veri merkezleri
- Kritik uygulamalar en az 2 AZ'de çalışmalı

### Multi-Region Architecture
- Global kullanıcılar için
- Disaster recovery için
- Route 53 ile traffic routing

### Design Patterns
```
Active-Active: Her region trafik alır
Active-Passive: Standby region sadece failover için
```

## 3. Compute Services

| Servis | Kullanım Senaryosu |
|--------|-------------------|
| **EC2** | Tam kontrol, özelleştirilmiş sunucu |
| **Lambda** | Serverless, event-driven |
| **ECS/EKS** | Container orchestration |
| **Fargate** | Serverless containers |

### Ölçekleme
- **Vertical**: Instance boyutunu artır (sınırlı)
- **Horizontal**: Instance sayısını artır (önerilen)
- **Auto Scaling Groups**: Talebe göre otomatik ölçekleme

## 4. Storage Services

| Servis | Tip | Kullanım |
|--------|-----|----------|
| **S3** | Object | Statik dosyalar, backup |
| **EBS** | Block | EC2 disk |
| **EFS** | File | Paylaşımlı file system |
| **Glacier** | Archive | Uzun süreli arşiv |

### S3 Storage Classes
- **Standard**: Sık erişilen veri
- **Standard-IA**: Nadir erişilen
- **One Zone-IA**: Tek AZ, düşük maliyet
- **Glacier**: Arşiv (dakikalar-saatler)
- **Glacier Deep Archive**: En ucuz, 12 saat erişim

## 5. Database Services

| Servis | Tip | Kullanım |
|--------|-----|----------|
| **RDS** | Relational | MySQL, PostgreSQL, Oracle |
| **Aurora** | Relational | AWS optimize, MySQL/PostgreSQL uyumlu |
| **DynamoDB** | NoSQL | Key-value, serverless |
| **ElastiCache** | In-Memory | Redis, Memcached |

### RDS vs DynamoDB
| RDS | DynamoDB |
|-----|----------|
| SQL sorguları | Key-value erişim |
| ACID transactions | Eventual consistency (default) |
| Vertikal ölçekleme | Yatay ölçekleme |
| Karmaşık ilişkiler | Basit veri modelleri |

## 6. Networking

### VPC (Virtual Private Cloud)
- İzole network ortamı
- Subnets: Public ve Private
- Route Tables: Trafik yönlendirme
- Internet Gateway: Dış dünya erişimi
- NAT Gateway: Private subnet → Internet

### Security
- **Security Groups**: Instance-level firewall (stateful)
- **Network ACLs**: Subnet-level firewall (stateless)
- **WAF**: Web Application Firewall
- **Shield**: DDoS koruması

## 7. Security & IAM

### IAM Best Practices
1. Root account kullanma
2. MFA aktifleştir
3. Least privilege prensibi
4. Roller > Kullanıcılar (EC2 için)
5. Access key'leri düzenli rotate et

### Encryption
- **At Rest**: KMS, S3 encryption
- **In Transit**: TLS/SSL, HTTPS

## 8. Disaster Recovery Strategies

| Strateji | RTO | Maliyet |
|----------|-----|---------|
| **Backup & Restore** | Saatler | Düşük |
| **Pilot Light** | Dakikalar | Orta |
| **Warm Standby** | Dakikalar | Yüksek |
| **Multi-Site Active** | Saniyeler | En Yüksek |

**RTO**: Recovery Time Objective (ne kadar sürede ayağa kalkar)
**RPO**: Recovery Point Objective (ne kadar veri kaybedilebilir)

## 9. Cost Optimization

### EC2 Pricing
- **On-Demand**: Tam fiyat, esneklik
- **Reserved**: 1-3 yıl taahhüt, %72'e kadar indirim
- **Spot**: Boş kapasite, %90'a kadar indirim (kesintiye uğrayabilir)
- **Savings Plans**: Taahhüt bazlı indirim

### Best Practices
- Right-sizing (CloudWatch metrics)
- Kullanılmayan kaynakları kapat
- S3 Lifecycle Policies
- Reserved Instances / Savings Plans

## 10. Sık Sorulan Mülakat Soruları

**S: Public vs Private subnet farkı?**
C: Public subnet direkt internet erişimine sahip (IGW route), Private subnet NAT üzerinden çıkar.

**S: Security Group vs NACL farkı?**
C: SG stateful (response otomatik izinli) ve instance-level. NACL stateless (her iki yön için kural gerekli) ve subnet-level.

**S: Highly available bir web uygulaması nasıl tasarlanır?**
C: Multi-AZ deployment, ALB ile load balancing, Auto Scaling Group, RDS Multi-AZ, S3 + CloudFront for static content.

**S: S3'te veri güvenliği nasıl sağlanır?**
C: Bucket policy, ACL, encryption (SSE-S3, SSE-KMS), versioning, MFA delete, access logging.
