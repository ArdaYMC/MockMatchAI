# DevOps Interview Guide

## 1. Temel Kavramlar

### CI/CD (Continuous Integration / Continuous Delivery)
- **CI (Sürekli Entegrasyon):** Kodun sık sık ana daldaki (main) repoya birleştirilmesi ve otomatik testlerden geçirilmesi.
- **CD (Sürekli Dağıtım):** Testten geçen kodun otomatik olarak production ortamına deploy edilmesi.
- Araçlar: Jenkins, GitHub Actions, GitLab CI, CircleCI.

### Infrastructure as Code (IaC)
Altyapının (sunucular, ağlar, load balancerlar) manuel değil, kod ile yönetilmesi.
- Avantajlar: Sürüm kontrolü, tekrar edilebilirlik, dokümantasyon yerine geçer.
- Araçlar: Terraform (Bulut bağımsız), AWS CloudFormation, Ansible (Konfigürasyon yönetimi).

### Containerization (Konteynerizasyon)
Uygulamanın tüm bağımlılıkları ile paketlenip her ortamda aynı çalışmasının sağlanması.
- **Docker:** En popüler konteyner motoru.
- **Image:** Uygulamanın şablonu (ReadOnly).
- **Container:** Image'ın çalışan hali.
- **Dockerfile:** Image oluşturma tarifi.

## 2. Kubernetes (K8s)

Konteyner orkestrasyon aracı. Binlerce konteynerı yönetir.

### Temel Bileşenler
- **Pod:** En küçük birim. İçinde bir veya daha fazla konteyner çalışır.
- **Node:** Podların çalıştığı sanal veya fiziksel sunucu.
- **Cluster:** Node havuzu.
- **Service:** Podlara sabit IP ve DNS ismi sağlar (ClusterIP, NodePort, LoadBalancer).
- **Ingress:** Dış dünyadan gelen trafiği servislere yönlendirir (HTTP/HTTPS routing).
- **ConfigMap & Secret:** Konfigürasyon ve hassas verileri (şifreler) tutar.

### Deployment Stratejileri
- **Rolling Update:** Eski podları yavaş yavaş yeni versiyonla değiştirir. Kesinti olmaz.
- **Blue/Green:** Yeni versiyon (Green) tamamen ayağa kalkar, trafik bir anda oraya aktarılır. Hızlı rollback sağlar.
- **Canary:** Trafiğin küçük bir kısmı (%5) yeni versiyona yönlendirilir, sorun yoksa artırılır.

## 3. Monitoring & Logging (Gözlemleme)

- **Monitoring:** Sistemin sağlığını sayısal verilerle izleme (CPU, RAM, Latency).
  - Araçlar: Prometheus, Grafana, Datadog.
- **Logging:** Uygulama çıktılarının toplanması ve aranması.
  - Araçlar: ELK Stack (Elasticsearch, Logstash, Kibana), Loki.
- **Tracing:** Bir isteğin mikroservisler arasındaki yolculuğunu takip etme.
  - Araçlar: Jaeger, Zipkin.

## 4. Git & Versiyon Kontrol

- **Git Flow:** Feature branch -> Pull Request -> Merge to Main.
- **Git Rebase vs Merge:**
  - Merge: Tarihçeyi korur, "merge commit" oluşturur.
  - Rebase: Tarihçeyi düzleştirir, daha temiz görünür ama çatışma (conflict) çözmek zor olabilir.
