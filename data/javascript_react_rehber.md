# JavaScript ve React Teknik Mülakat Rehberi

## 1. JavaScript Temelleri

### Değişkenler
```javascript
var x = 10;    // Function scope, hoisting var
let y = 20;    // Block scope, hoisting yok (TDZ)
const z = 30;  // Block scope, değiştirilemez
```

### Veri Tipleri
```javascript
// Primitive (İlkel)
let str = "metin";        // String
let num = 42;             // Number
let bool = true;          // Boolean
let undef = undefined;    // Undefined
let nul = null;           // Null
let sym = Symbol("id");   // Symbol
let big = 9007199254740991n; // BigInt

// Reference (Referans)
let arr = [1, 2, 3];      // Array
let obj = {a: 1};         // Object
let func = () => {};      // Function
```

### Equality (Eşitlik)
```javascript
// == (loose equality) - tip dönüşümü yapar
"5" == 5      // true
null == undefined  // true

// === (strict equality) - tip dönüşümü yapmaz
"5" === 5     // false
null === undefined  // false
```

### Truthy ve Falsy
```javascript
// Falsy değerler:
false, 0, "", null, undefined, NaN

// Truthy = Falsy olmayan her şey
if ([]) console.log("Boş array truthy!");
if ({}) console.log("Boş object truthy!");
```

## 2. Fonksiyonlar

### Fonksiyon Türleri
```javascript
// Function Declaration (Hoisting var)
function topla(a, b) {
    return a + b;
}

// Function Expression
const cikar = function(a, b) {
    return a - b;
};

// Arrow Function
const carp = (a, b) => a * b;

// IIFE (Immediately Invoked Function Expression)
(function() {
    console.log("Hemen çalışır!");
})();
```

### this Bağlamı
```javascript
// Regular function: çağrıldığı yere göre
const obj = {
    name: "Ali",
    greet: function() {
        console.log(this.name);  // "Ali"
    }
};

// Arrow function: lexical scope (tanımlandığı yerdeki this)
const obj2 = {
    name: "Veli",
    greet: () => {
        console.log(this.name);  // undefined (window.name)
    }
};

// bind, call, apply
func.call(context, arg1, arg2);     // Hemen çağır
func.apply(context, [arg1, arg2]);  // Hemen çağır (array)
const boundFunc = func.bind(context); // Yeni fonksiyon döndür
```

## 3. Closure (Kapanış)

İç fonksiyonun dış fonksiyonun değişkenlerine erişebilmesi.

```javascript
function disaridakiFonksiyon(x) {
    return function iceridekiFonksiyon(y) {
        return x + y;  // x'e erişebilir (closure)
    };
}

const artiBes = disaridakiFonksiyon(5);
artiBes(3);  // 8

// Pratik örnek: Counter
function counter() {
    let count = 0;
    return {
        increment: () => ++count,
        decrement: () => --count,
        getCount: () => count
    };
}
```

## 4. Promise ve Async/Await

### Promise
```javascript
const promise = new Promise((resolve, reject) => {
    setTimeout(() => {
        resolve("Başarılı!");
        // veya reject(new Error("Hata!"));
    }, 1000);
});

promise
    .then(result => console.log(result))
    .catch(error => console.error(error))
    .finally(() => console.log("Bitti"));

// Promise.all - Hepsi tamamlanınca
Promise.all([p1, p2, p3]).then(results => {});

// Promise.race - İlk tamamlanan
Promise.race([p1, p2, p3]).then(firstResult => {});

// Promise.allSettled - Hepsi sonuçlanınca (başarılı veya başarısız)
Promise.allSettled([p1, p2]).then(results => {});
```

### Async/Await
```javascript
async function fetchData() {
    try {
        const response = await fetch('/api/data');
        const data = await response.json();
        return data;
    } catch (error) {
        console.error('Hata:', error);
        throw error;
    }
}

// Paralel çalıştırma
async function paralel() {
    const [user, posts] = await Promise.all([
        fetchUser(),
        fetchPosts()
    ]);
}
```

## 5. Event Loop

JavaScript'in tek thread'li çalışma modeli.

```
    ┌───────────────────────────┐
┌──>│       Call Stack          │
│   └───────────────────────────┘
│   ┌───────────────────────────┐
│   │       Web APIs            │
│   │   (setTimeout, fetch)     │
│   └───────────────────────────┘
│   ┌───────────────────────────┐
│   │    Microtask Queue        │◄───── Promise callbacks
│   └───────────────────────────┘
│   ┌───────────────────────────┐
└───│    Macrotask Queue        │◄───── setTimeout, setInterval
    └───────────────────────────┘
```

```javascript
console.log('1');
setTimeout(() => console.log('2'), 0);
Promise.resolve().then(() => console.log('3'));
console.log('4');
// Çıktı: 1, 4, 3, 2
```

---

# React

## 6. Component (Bileşen)

### Functional Component
```jsx
function Welcome(props) {
    return <h1>Merhaba, {props.name}</h1>;
}

// Arrow function
const Welcome = ({ name }) => <h1>Merhaba, {name}</h1>;
```

### Class Component (Eski yöntem)
```jsx
class Welcome extends React.Component {
    render() {
        return <h1>Merhaba, {this.props.name}</h1>;
    }
}
```

## 7. Hooks

### useState
```jsx
import { useState } from 'react';

function Counter() {
    const [count, setCount] = useState(0);
    
    // Fonksiyonel güncelleme (önceki değere dayalı)
    const increment = () => setCount(prev => prev + 1);
    
    return (
        <div>
            <p>Sayaç: {count}</p>
            <button onClick={increment}>Artır</button>
        </div>
    );
}
```

### useEffect
```jsx
import { useEffect, useState } from 'react';

function DataFetcher({ userId }) {
    const [data, setData] = useState(null);
    
    useEffect(() => {
        // Component mount olduğunda
        fetchData(userId).then(setData);
        
        // Cleanup (unmount veya dependency değiştiğinde)
        return () => {
            // Temizlik işlemleri
        };
    }, [userId]); // Dependency array
    
    // [] = Sadece mount'ta çalışır
    // [userId] = userId değiştiğinde çalışır
    // dependency yok = Her render'da çalışır
}
```

### useContext
```jsx
const ThemeContext = React.createContext('light');

function App() {
    return (
        <ThemeContext.Provider value="dark">
            <Toolbar />
        </ThemeContext.Provider>
    );
}

function ThemedButton() {
    const theme = useContext(ThemeContext);
    return <button className={theme}>Tema: {theme}</button>;
}
```

### useRef
```jsx
function TextInput() {
    const inputRef = useRef(null);
    
    const focusInput = () => {
        inputRef.current.focus();
    };
    
    return (
        <>
            <input ref={inputRef} type="text" />
            <button onClick={focusInput}>Odaklan</button>
        </>
    );
}
```

### useMemo ve useCallback
```jsx
// useMemo: Hesaplanmış değeri cached tutar
const expensiveValue = useMemo(() => {
    return computeExpensiveValue(a, b);
}, [a, b]);

// useCallback: Fonksiyonu cached tutar
const memoizedCallback = useCallback(() => {
    doSomething(a, b);
}, [a, b]);
```

### useReducer
```jsx
const initialState = { count: 0 };

function reducer(state, action) {
    switch (action.type) {
        case 'increment':
            return { count: state.count + 1 };
        case 'decrement':
            return { count: state.count - 1 };
        default:
            throw new Error();
    }
}

function Counter() {
    const [state, dispatch] = useReducer(reducer, initialState);
    return (
        <>
            Sayaç: {state.count}
            <button onClick={() => dispatch({ type: 'increment' })}>+</button>
        </>
    );
}
```

## 8. Virtual DOM

React, gerçek DOM yerine sanal bir DOM kullanır.

**Çalışma Prensibi:**
1. State değiştiğinde yeni Virtual DOM oluşturulur
2. Yeni ve eski Virtual DOM karşılaştırılır (Diffing)
3. Sadece değişen kısımlar gerçek DOM'a uygulanır (Reconciliation)

**Avantajları:**
- Batch updates (toplu güncellemeler)
- Minimum DOM manipülasyonu
- Daha hızlı render

## 9. Mülakat Soruları

### S: var, let, const arasındaki fark nedir?
**C:** 
- `var`: Function scope, hoisting var, tekrar tanımlanabilir
- `let`: Block scope, TDZ, tekrar tanımlanabilir
- `const`: Block scope, TDZ, tekrar tanımlanamaz (reference tiplerinde içerik değişebilir)

### S: Closure nedir ve neden kullanılır?
**C:** İç fonksiyonun dış fonksiyonun scope'una erişebilmesidir. Data privacy, state koruma ve callback'lerde kullanılır.

### S: useEffect'te dependency array ne işe yarar?
**C:** 
- `[]`: Sadece mount'ta çalışır
- `[dep]`: Dependency değiştiğinde çalışır
- Boş: Her render'da çalışır

### S: useMemo ve useCallback farkı nedir?
**C:** 
- `useMemo`: Değer hesaplamasını cache'ler
- `useCallback`: Fonksiyon referansını cache'ler

### S: React'ta key prop neden önemli?
**C:** React'ın liste elemanlarını verimli şekilde güncellemesi için gereklidir. Benzersiz ve sabit olmalıdır (index kullanmaktan kaçının).
