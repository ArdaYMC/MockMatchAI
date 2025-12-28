# Veri Yapıları ve Algoritmalar Mülakat Rehberi

## 1. Zaman ve Uzay Karmaşıklığı (Big O)

### Zaman Karmaşıklığı
| Notasyon | İsim | Örnek |
|----------|------|-------|
| O(1) | Sabit | Array erişimi, hash lookup |
| O(log n) | Logaritmik | Binary search |
| O(n) | Lineer | Tek döngü |
| O(n log n) | Log-lineer | Merge sort, Quick sort |
| O(n²) | Karesel | İç içe döngü |
| O(2ⁿ) | Üstel | Recursive Fibonacci |
| O(n!) | Faktöriyel | Permütasyonlar |

### Karmaşıklık Karşılaştırması
```
Hızlı ─────────────────────────────────> Yavaş
O(1) < O(log n) < O(n) < O(n log n) < O(n²) < O(2ⁿ) < O(n!)
```

## 2. Array (Dizi)

### Temel Operasyonlar
| Operasyon | Zaman |
|-----------|-------|
| Erişim | O(1) |
| Arama | O(n) |
| Ekleme (sona) | O(1) |
| Ekleme (başa/ortaya) | O(n) |
| Silme | O(n) |

### Yaygın Teknikler

**Two Pointers (İki İşaretçi)**
```python
def iki_toplam(arr, hedef):
    sol, sag = 0, len(arr) - 1
    while sol < sag:
        toplam = arr[sol] + arr[sag]
        if toplam == hedef:
            return [sol, sag]
        elif toplam < hedef:
            sol += 1
        else:
            sag -= 1
    return []
```

**Sliding Window (Kayan Pencere)**
```python
def max_alt_dizi_toplami(arr, k):
    """K uzunluğunda max toplam alt dizi"""
    pencere_toplam = sum(arr[:k])
    max_toplam = pencere_toplam
    
    for i in range(k, len(arr)):
        pencere_toplam = pencere_toplam - arr[i-k] + arr[i]
        max_toplam = max(max_toplam, pencere_toplam)
    
    return max_toplam
```

## 3. Linked List (Bağlı Liste)

### Yapı
```python
class Node:
    def __init__(self, val):
        self.val = val
        self.next = None

class LinkedList:
    def __init__(self):
        self.head = None
```

### Operasyonlar
| Operasyon | Zaman |
|-----------|-------|
| Erişim | O(n) |
| Arama | O(n) |
| Ekleme (başa) | O(1) |
| Ekleme (sona) | O(n) veya O(1) tail ile |
| Silme | O(n) |

### Yaygın Problemler
```python
# Listeyi tersine çevir
def tersine_cevir(head):
    onceki = None
    suanki = head
    
    while suanki:
        sonraki = suanki.next
        suanki.next = onceki
        onceki = suanki
        suanki = sonraki
    
    return onceki

# Döngü tespit (Floyd's Cycle Detection)
def dongu_var_mi(head):
    yavas = hizli = head
    
    while hizli and hizli.next:
        yavas = yavas.next
        hizli = hizli.next.next
        if yavas == hizli:
            return True
    
    return False
```

## 4. Stack (Yığın) - LIFO

```python
class Stack:
    def __init__(self):
        self.items = []
    
    def push(self, item):  # O(1)
        self.items.append(item)
    
    def pop(self):  # O(1)
        return self.items.pop()
    
    def peek(self):  # O(1)
        return self.items[-1]
    
    def is_empty(self):
        return len(self.items) == 0
```

### Kullanım Alanları
- Parantez eşleştirme
- Undo/Redo işlemleri
- DFS (Depth-First Search)
- Expression değerlendirme

## 5. Queue (Kuyruk) - FIFO

```python
from collections import deque

class Queue:
    def __init__(self):
        self.items = deque()
    
    def enqueue(self, item):  # O(1)
        self.items.append(item)
    
    def dequeue(self):  # O(1)
        return self.items.popleft()
    
    def front(self):
        return self.items[0]
```

### Kullanım Alanları
- BFS (Breadth-First Search)
- Task scheduling
- Print queue

## 6. Hash Table (Hash Tablosu)

```python
# Python'da dictionary
hash_table = {}
hash_table["anahtar"] = "deger"  # O(1) ortalama
deger = hash_table["anahtar"]    # O(1) ortalama
```

### Operasyonlar
| Operasyon | Ortalama | En Kötü |
|-----------|----------|---------|
| Arama | O(1) | O(n) |
| Ekleme | O(1) | O(n) |
| Silme | O(1) | O(n) |

### Çarpışma Çözümleri
1. **Chaining**: Her bucket'ta linked list
2. **Open Addressing**: Sonraki boş yere yerleştir

## 7. Tree (Ağaç)

### Binary Tree
```python
class TreeNode:
    def __init__(self, val):
        self.val = val
        self.left = None
        self.right = None
```

### Traversal (Gezinti)
```python
# Inorder (Sol-Kök-Sağ) - BST için sıralı verir
def inorder(node):
    if node:
        inorder(node.left)
        print(node.val)
        inorder(node.right)

# Preorder (Kök-Sol-Sağ)
def preorder(node):
    if node:
        print(node.val)
        preorder(node.left)
        preorder(node.right)

# Postorder (Sol-Sağ-Kök)
def postorder(node):
    if node:
        postorder(node.left)
        postorder(node.right)
        print(node.val)

# Level Order (BFS)
def level_order(root):
    if not root:
        return []
    queue = [root]
    result = []
    while queue:
        node = queue.pop(0)
        result.append(node.val)
        if node.left:
            queue.append(node.left)
        if node.right:
            queue.append(node.right)
    return result
```

### Binary Search Tree (BST)
- Sol alt ağaç < Kök < Sağ alt ağaç
- Arama, ekleme, silme: O(log n) ortalama, O(n) en kötü

```python
def bst_ara(root, hedef):
    if not root or root.val == hedef:
        return root
    if hedef < root.val:
        return bst_ara(root.left, hedef)
    return bst_ara(root.right, hedef)
```

## 8. Graph (Graf)

### Gösterim
```python
# Adjacency List (Komşuluk Listesi)
graph = {
    'A': ['B', 'C'],
    'B': ['A', 'D'],
    'C': ['A', 'D'],
    'D': ['B', 'C']
}

# Adjacency Matrix
#     A  B  C  D
# A [[0, 1, 1, 0],
# B  [1, 0, 0, 1],
# C  [1, 0, 0, 1],
# D  [0, 1, 1, 0]]
```

### BFS (Genişlik Öncelikli Arama)
```python
from collections import deque

def bfs(graph, baslangic):
    ziyaret = set()
    kuyruk = deque([baslangic])
    ziyaret.add(baslangic)
    
    while kuyruk:
        dugum = kuyruk.popleft()
        print(dugum)
        
        for komsu in graph[dugum]:
            if komsu not in ziyaret:
                ziyaret.add(komsu)
                kuyruk.append(komsu)
```

### DFS (Derinlik Öncelikli Arama)
```python
def dfs(graph, baslangic, ziyaret=None):
    if ziyaret is None:
        ziyaret = set()
    
    ziyaret.add(baslangic)
    print(baslangic)
    
    for komsu in graph[baslangic]:
        if komsu not in ziyaret:
            dfs(graph, komsu, ziyaret)
```

## 9. Sıralama Algoritmaları

| Algoritma | En İyi | Ortalama | En Kötü | Uzay |
|-----------|--------|----------|---------|------|
| Bubble Sort | O(n) | O(n²) | O(n²) | O(1) |
| Selection Sort | O(n²) | O(n²) | O(n²) | O(1) |
| Insertion Sort | O(n) | O(n²) | O(n²) | O(1) |
| Merge Sort | O(n log n) | O(n log n) | O(n log n) | O(n) |
| Quick Sort | O(n log n) | O(n log n) | O(n²) | O(log n) |
| Heap Sort | O(n log n) | O(n log n) | O(n log n) | O(1) |

### Quick Sort
```python
def quick_sort(arr):
    if len(arr) <= 1:
        return arr
    
    pivot = arr[len(arr) // 2]
    sol = [x for x in arr if x < pivot]
    orta = [x for x in arr if x == pivot]
    sag = [x for x in arr if x > pivot]
    
    return quick_sort(sol) + orta + quick_sort(sag)
```

### Merge Sort
```python
def merge_sort(arr):
    if len(arr) <= 1:
        return arr
    
    orta = len(arr) // 2
    sol = merge_sort(arr[:orta])
    sag = merge_sort(arr[orta:])
    
    return merge(sol, sag)

def merge(sol, sag):
    sonuc = []
    i = j = 0
    
    while i < len(sol) and j < len(sag):
        if sol[i] <= sag[j]:
            sonuc.append(sol[i])
            i += 1
        else:
            sonuc.append(sag[j])
            j += 1
    
    sonuc.extend(sol[i:])
    sonuc.extend(sag[j:])
    return sonuc
```

## 10. Binary Search (İkili Arama)

```python
def binary_search(arr, hedef):
    sol, sag = 0, len(arr) - 1
    
    while sol <= sag:
        orta = (sol + sag) // 2
        
        if arr[orta] == hedef:
            return orta
        elif arr[orta] < hedef:
            sol = orta + 1
        else:
            sag = orta - 1
    
    return -1  # Bulunamadı
```

## 11. Dynamic Programming

### Fibonacci
```python
# Top-down (Memoization)
def fib_memo(n, memo={}):
    if n in memo:
        return memo[n]
    if n <= 1:
        return n
    memo[n] = fib_memo(n-1, memo) + fib_memo(n-2, memo)
    return memo[n]

# Bottom-up (Tabulation)
def fib_tab(n):
    if n <= 1:
        return n
    dp = [0] * (n + 1)
    dp[1] = 1
    for i in range(2, n + 1):
        dp[i] = dp[i-1] + dp[i-2]
    return dp[n]
```

## 12. Mülakat İpuçları

1. **Problemi anlat** - Soruyu kendi cümlelerinle tekrar et
2. **Örneklerle doğrula** - Edge case'leri düşün
3. **Brute force çözüm** - Önce basit çözümü anlat
4. **Optimize et** - Zaman/uzay karmaşıklığını iyileştir
5. **Kod yaz** - Temiz, okunabilir kod
6. **Test et** - Kodu örneklerle test et
