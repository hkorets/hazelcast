# Hazelcast Lab 2 — Distributed Map

## Структура проєкту

```
hazelcast-lab/
├── docker-compose.yml          # 3 ноди Hazelcast + Management Center
├── config/
│   └── hazelcast.yaml          # конфіг нод (backup, bounded queue)
├── requirements.txt
├── distributed-map/
│   ├── fill_map.py             # записати 1000 значень
│   └── check_map.py            # перевірити розмір після падінь нод
├── locking/
│   ├── no_lock.py              # інкремент без блокування
│   ├── pessimistic_lock.py     # інкремент з песимістичним локом
│   └── optimistic_lock.py      # інкремент з оптимістичним локом
└── queue/
    ├── producer.py             # пише 1..100 у чергу
    └── consumer.py             # читає з черги
```

---

## Крок 1 — Запуск кластеру

```bash
pip install -r requirements.txt

docker-compose up -d
```

Перевірити що всі 3 ноди в кластері (чекаємо ~10 секунд):
```bash
docker logs hz1 | grep "Members {"
# має показати: Members {size:3, ver:3}
```

Management Center: http://localhost:8080  
(логін: `admin`, пароль задається при першому відкритті)

---

## Крок 2 — Distributed Map (1000 ключів)

```bash
cd distributed-map
python fill_map.py
```

Після цього в Management Center: **Maps → test-map → Partitions** — побачите розподіл ~333 ключів на кожну ноду.

### Сценарій 1 — відключити 1 ноду
```bash
docker stop hz3
python check_map.py
# очікується: 1001/1001 ✅
```

### Сценарій 2 — послідовне відключення 2 нод
```bash
docker stop hz3
# чекаємо 5 секунд поки кластер перебалансується
docker stop hz2
python check_map.py
# очікується: 1001/1001 ✅
```

### Сценарій 3 — одночасне відключення 2 нод (kill -9)
```bash
docker kill hz2 hz3
python check_map.py
# очікується: ~667/1001 ❌ (втрата ~334 записів)
```

### Як уникнути втрати — змінити backup-count
У `config/hazelcast.yaml` змінити `backup-count: 1` на `backup-count: 2`, перезапустити:
```bash
docker-compose down && docker-compose up -d
# знову запустити fill_map.py, потім docker kill hz2 hz3
# тепер check_map.py покаже 1001/1001 ✅
```

---

## Крок 3 — Тестування блокувань

Для кожного сценарію: **відкрити 3 термінали одночасно**.

### Без блокування
```bash
# Термінал 1:
python no_lock.py 1
# Термінал 2:
python no_lock.py 2
# Термінал 3:
python no_lock.py 3
# Результат: значення << 30000 (race condition)
```

### Песимістичне блокування
```bash
# Термінал 1:
python pessimistic_lock.py 1
# Термінал 2:
python pessimistic_lock.py 2
# Термінал 3:
python pessimistic_lock.py 3
# Результат: 30000 ✅, час ~50-60с
```

### Оптимістичне блокування
```bash
# Термінал 1:
python optimistic_lock.py 1
# Термінал 2:
python optimistic_lock.py 2
# Термінал 3:
python optimistic_lock.py 3
# Результат: 30000 ✅, час ~35-45с (швидше за песимістичне)
```

---

## Крок 4 — Bounded Queue

Відкрити **3 термінали**:

```bash
# Термінал 1 (консьюмер):
cd queue
python consumer.py 1

# Термінал 2 (консьюмер):
python consumer.py 2

# Термінал 3 (продюсер — запустити після консьюмерів):
python producer.py
```

**Тест поведінки при заповненій черзі** — запустити продюсер БЕЗ консьюмерів:
```bash
python producer.py
# продюсер заблокується після запису 10-го елемента і чекатиме
```

---

## Зупинка

```bash
docker-compose down
```
