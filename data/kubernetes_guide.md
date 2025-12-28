# Kubernetes Interview Guide

## 1. Kubernetes Nedir?

Kubernetes (K8s), konteynerleştirilmiş uygulamaların dağıtımını, ölçeklenmesini ve yönetimini otomatikleştiren açık kaynaklı bir konteyner orkestrasyon platformudur.

### Temel Özellikler
- **Otomatik Dağıtım**: Konteynerleri otomatik olarak düzenler
- **Self-Healing**: Başarısız konteynerleri yeniden başlatır
- **Yatay Ölçekleme**: Talebe göre replica sayısını artırır/azaltır
- **Load Balancing**: Trafiği sağlıklı pod'lara dağıtır
- **Rollout & Rollback**: Güncellemeleri kademeli yapar, sorunlarda geri alır

## 2. Mimari Bileşenler

### Control Plane (Master Node)
| Bileşen | Görev |
|---------|-------|
| **kube-apiserver** | Tüm REST komutlarının giriş noktası |
| **etcd** | Cluster state ve konfigürasyonunu saklayan key-value store |
| **kube-scheduler** | Pod'ları uygun node'lara atar |
| **controller-manager** | Desired state ile actual state'i eşleştirir |

### Data Plane (Worker Node)
| Bileşen | Görev |
|---------|-------|
| **kubelet** | Pod'ların çalıştığını garanti eder |
| **kube-proxy** | Network kurallarını yönetir, load balancing yapar |
| **Container Runtime** | Konteynerleri çalıştırır (containerd, CRI-O) |

## 3. Temel Kubernetes Objeleri

### Pod
- En küçük dağıtılabilir birim
- Bir veya daha fazla konteyner içerir
- Aynı network namespace ve storage'ı paylaşır

### Deployment
- Pod'ların declarative yönetimi
- Rolling updates ve rollback desteği
- ReplicaSet'leri yönetir

### Service
Pod'lara stabil network endpoint sağlar:
- **ClusterIP**: Sadece cluster içi erişim (default)
- **NodePort**: Her node'da sabit port açar
- **LoadBalancer**: Cloud provider'ın LB'sini kullanır
- **ExternalName**: Harici DNS'e yönlendirir

### ConfigMap & Secret
- **ConfigMap**: Hassas olmayan konfigürasyon verileri
- **Secret**: Şifreler, API key'ler (base64 encoded)

### StatefulSet vs Deployment
| Özellik | Deployment | StatefulSet |
|---------|------------|-------------|
| Pod İsimleri | Rastgele | Sıralı (app-0, app-1) |
| Storage | Paylaşımlı | Pod başına PVC |
| Kullanım | Stateless uygulamalar | Veritabanları |

## 4. Networking

### Ingress
- HTTP/HTTPS trafiğini yönetir
- SSL termination
- Path-based routing
- Virtual hosting

### Network Policy
Pod'lar arası trafiği kısıtlar (firewall kuralları gibi).

## 5. Ölçekleme

### Horizontal Pod Autoscaler (HPA)
CPU/memory kullanımına göre pod sayısını otomatik ayarlar:
```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
spec:
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      targetAverageUtilization: 70
```

### Cluster Autoscaler
Node sayısını talebe göre artırır/azaltır.

## 6. Sık Sorulan Mülakat Soruları

**S: Pod ile Container arasındaki fark nedir?**
C: Pod, bir veya daha fazla container'ı barındıran en küçük dağıtılabilir birimdir. Container'lar Pod içinde aynı network ve storage'ı paylaşır.

**S: Liveness ve Readiness Probe farkı nedir?**
C: Liveness Probe container'ın yaşayıp yaşamadığını kontrol eder (başarısız olursa restart). Readiness Probe container'ın trafik almaya hazır olup olmadığını kontrol eder.

**S: kubectl komutları:**
- `kubectl get pods` - Pod'ları listele
- `kubectl describe pod <name>` - Pod detayları
- `kubectl logs <pod>` - Container logları
- `kubectl exec -it <pod> -- /bin/sh` - Pod'a bağlan
