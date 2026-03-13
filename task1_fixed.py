
import threading
import random
import time

NUM_ACCOUNTS = 150
NUM_THREADS = 1200
TRANSFER_DURATION = 3  

accounts = [random.randint(100, 1000) for _ in range(NUM_ACCOUNTS)]
account_locks = [threading.Lock() for _ in range(NUM_ACCOUNTS)]

transfer_count = 0
transfer_count_lock = threading.Lock()


def total_money():
    return sum(accounts)


def transfer_fixed_race(from_id: int, to_id: int, amount: int):
  
    with account_locks[from_id]:
        with account_locks[to_id]:
            if accounts[from_id] >= amount:
                accounts[from_id] -= amount
                accounts[to_id] += amount


def transfer_fixed_deadlock(from_id: int, to_id: int, amount: int):

    first, second = (from_id, to_id) if from_id < to_id else (to_id, from_id)
    with account_locks[first]:
        with account_locks[second]:
            if accounts[from_id] >= amount:
                accounts[from_id] -= amount
                accounts[to_id] += amount


def worker_fixed(stop_event: threading.Event):
    global transfer_count
    while not stop_event.is_set():
        from_id = random.randint(0, NUM_ACCOUNTS - 1)
        to_id = random.randint(0, NUM_ACCOUNTS - 1)
        if from_id == to_id:
            continue
        amount = random.randint(1, 50)
        transfer_fixed_deadlock(from_id, to_id, amount)
        with transfer_count_lock:
            transfer_count += 1


def demo_race_fixed():
    global transfer_count, accounts
    accounts = [random.randint(100, 1000) for _ in range(NUM_ACCOUNTS)]
    transfer_count = 0

    money_before = total_money()
    print(f"\n{'='*55}")
    print("  ДЕМОНСТРАЦІЯ: Race Condition (З синхронізацією Lock)")
    print(f"{'='*55}")
    print(f"  Рахунків:        {NUM_ACCOUNTS}")
    print(f"  Потоків:         {NUM_THREADS}")
    print(f"  Грошей до:       {money_before}")

    stop_event = threading.Event()
    threads = [threading.Thread(target=worker_fixed, args=(stop_event,), daemon=True)
               for _ in range(NUM_THREADS)]

    start = time.time()
    for t in threads:
        t.start()
    time.sleep(TRANSFER_DURATION)
    stop_event.set()
    for t in threads:
        t.join(timeout=5)
    elapsed = time.time() - start

    money_after = total_money()
    negative = sum(1 for b in accounts if b < 0)

    print(f"  Грошей після:    {money_after}")
    print(f"  Різниця:         {money_after - money_before}  ← має бути 0!")
    print(f"  Від'ємних рах.:  {negative}")
    print(f"  Переказів:       {transfer_count}")
    print(f"  Час:             {elapsed:.2f}с")

    if money_after == money_before and negative == 0:
        print(f"\n  ✅ Race Condition виправлено: сума збереглась!")
    else:
        print(f"\n  ❌ Щось пішло не так...")


def demo_deadlock_fixed():
    print(f"\n{'='*55}")
    print("  ДЕМОНСТРАЦІЯ: Deadlock (З упорядкуванням lock-ів)")
    print(f"{'='*55}")
    print("  Запускаємо 2 потоки з ФІКСОВАНИМ порядком lock-ів...")

    results = []

    def safe_thread(a, b, label):
        transfer_fixed_deadlock(a, b, 10)
        results.append(f"  {label}: завершився успішно ✅")

    t1 = threading.Thread(target=safe_thread, args=(0, 1, "Потік-A (0→1)"))
    t2 = threading.Thread(target=safe_thread, args=(1, 0, "Потік-B (1→0)"))

    t1.start()
    t2.start()
    t1.join(timeout=3.0)
    t2.join(timeout=3.0)

    if t1.is_alive() or t2.is_alive():
        print("  ❌ Потоки зависли (несподіваний deadlock)")
    else:
        for r in results:
            print(r)
        print("  ✅ Обидва потоки завершились — Deadlock усунено!")


def benchmark():
    global transfer_count, accounts

    print(f"\n{'='*55}")
    print("  БЕНЧМАРК: залежність від кількості потоків")
    print(f"{'='*55}")
    print(f"  {'Потоки':>8}  {'Переказів':>12}  {'Час (с)':>10}  {'Переказів/с':>14}")
    print(f"  {'-'*8}  {'-'*12}  {'-'*10}  {'-'*14}")

    results = []

    for n_threads in [50, 200, 500, 1000, 1200]:
        accounts = [random.randint(100, 1000) for _ in range(NUM_ACCOUNTS)]
        transfer_count = 0

        stop_event = threading.Event()
        threads = [threading.Thread(target=worker_fixed, args=(stop_event,), daemon=True)
                   for _ in range(n_threads)]

        start = time.time()
        for t in threads:
            t.start()
        time.sleep(2)
        stop_event.set()
        for t in threads:
            t.join(timeout=5)
        elapsed = time.time() - start

        tps = transfer_count / elapsed
        results.append((n_threads, transfer_count, elapsed, tps))
        print(f"  {n_threads:>8}  {transfer_count:>12}  {elapsed:>10.2f}  {tps:>14.0f}")

    return results


if __name__ == "__main__":
    print("\n" + "="*55)
    print("  ЛАБОРАТОРНА РОБОТА — ЗАДАЧА 1 (FIXED версія)")
    print("="*55)
    demo_race_fixed()
    demo_deadlock_fixed()
    benchmark()
    print("\nГотово.\n")