
import threading
import random
import time

NUM_ACCOUNTS = 150
NUM_THREADS = 50
TRANSFER_DURATION = 3

accounts = [random.randint(100, 1000) for _ in range(NUM_ACCOUNTS)]
account_locks = [threading.Lock() for _ in range(NUM_ACCOUNTS)]
transfer_count = 0


def total_money():
    return sum(accounts)


def transfer_race_condition(from_id, to_id, amount):
    if accounts[from_id] >= amount:
        accounts[from_id] -= amount
        accounts[to_id] += amount


def transfer_deadlock(from_id, to_id, amount):
    with account_locks[from_id]:
        time.sleep(0.001)
        with account_locks[to_id]:
            if accounts[from_id] >= amount:
                accounts[from_id] -= amount
                accounts[to_id] += amount


def worker_race(stop_event):
    global transfer_count
    while not stop_event.is_set():
        f = random.randint(0, NUM_ACCOUNTS - 1)
        t = random.randint(0, NUM_ACCOUNTS - 1)
        if f == t:
            continue
        transfer_race_condition(f, t, random.randint(1, 50))
        transfer_count += 1  # теж Race Condition на лічильнику


def demo_race_condition():
    global transfer_count, accounts
    accounts = [random.randint(100, 1000) for _ in range(NUM_ACCOUNTS)]
    transfer_count = 0
    money_before = total_money()

    print(f"\n{'='*55}")
    print("  ДЕМОНСТРАЦІЯ: Race Condition (БЕЗ синхронізації)")
    print(f"{'='*55}")
    print(f"  Рахунків:        {NUM_ACCOUNTS}")
    print(f"  Потоків:         {NUM_THREADS}")
    print(f"  Грошей до:       {money_before}")

    stop_event = threading.Event()
    threads = [
        threading.Thread(target=worker_race, args=(stop_event,), daemon=True)
        for _ in range(NUM_THREADS)
    ]

    start = time.time()
    for t in threads:
        t.start()

    print(f"  Потоки запущено. Виконуємо {TRANSFER_DURATION}с...", flush=True)
    time.sleep(TRANSFER_DURATION)  
    stop_event.set()               
    elapsed = time.time() - start

    money_after = total_money()
    negative = sum(1 for b in accounts if b < 0)
    diff = money_after - money_before

    print(f"  Грошей після:    {money_after}")
    print(f"  Різниця:         {diff}  <- має бути 0!")
    print(f"  Від'ємних рах.:  {negative}")
    print(f"  Переказів:       {transfer_count}")
    print(f"  Час:             {elapsed:.2f}с")

    if diff != 0 or negative > 0:
        print(f"\n  *** RACE CONDITION: сума змінилась на {diff},"
              f" від'ємних рахунків: {negative} ***")
    else:
        print(f"\n  Race Condition не проявилась (Python GIL захищає прості операції).")
        print(f"  Примітка: у реальних системах без GIL (Java, C++) баланс став би від'ємним.")


def demo_deadlock():
    print(f"\n{'='*55}")
    print("  ДЕМОНСТРАЦІЯ: Deadlock (БЕЗ упорядкування lock-ів)")
    print(f"{'='*55}")
    print("  2 потоки з перехресним захопленням lock-ів, чекаємо 2с...")

    results = []

    def deadlock_thread(a, b, label):
        transfer_deadlock(a, b, 10)
        results.append(f"  {label}: завершився")

    t1 = threading.Thread(target=deadlock_thread, args=(0, 1, "Потік-A (lock 0->1)"), daemon=True)
    t2 = threading.Thread(target=deadlock_thread, args=(1, 0, "Потік-B (lock 1->0)"), daemon=True)

    t1.start()
    t2.start()
    t1.join(timeout=2.0)
    t2.join(timeout=2.0)

    if t1.is_alive() or t2.is_alive():
        print(f"  *** DEADLOCK: потоки зависли (таймаут 2с) ***")
        print(f"      Потік-A живий: {t1.is_alive()}")
        print(f"      Потік-B живий: {t2.is_alive()}")
    else:
        for r in results:
            print(r)
        print("  Deadlock не спрацював цього разу — спробуйте ще раз.")


if __name__ == "__main__":
    print("\n" + "="*55)
    print("  ЛАБОРАТОРНА РОБОТА — ЗАДАЧА 1 (BROKEN версія)")
    print("="*55)
    demo_race_condition()
    demo_deadlock()
    print("\nГотово.\n")