
import subprocess
import socket
import time
import random
import os
import json
import tempfile
import struct

_DIR = os.path.dirname(os.path.abspath(__file__))
NODE_LOGGER_QUEUE  = os.path.join(_DIR, "node_logger_queue.js")
NODE_LOGGER_FILE   = os.path.join(_DIR, "node_logger_file.js")
NODE_LOGGER_SOCKET = os.path.join(_DIR, "node_logger_socket.js")

ITERATIONS = 100

def method_queue(iterations=ITERATIONS):
    print("\n[Метод 1] Message Passing (stdin/stdout pipe з Node.js)")

    proc = subprocess.Popen(
        ["node", NODE_LOGGER_QUEUE],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, text=True, bufsize=1,
    )

    times, errors = [], 0
    for _ in range(iterations):
        number = random.randint(1, 1_000_000)
        t0 = time.perf_counter()
        proc.stdin.write(f"{number}\n")
        proc.stdin.flush()
        response = proc.stdout.readline().strip()
        t1 = time.perf_counter()
        try:
            if int(response) != number:
                errors += 1
        except ValueError:
            errors += 1
        times.append((t1 - t0) * 1000)

    proc.stdin.close()
    proc.wait(timeout=5)

    avg, mn, mx = sum(times)/len(times), min(times), max(times)
    print(f"  Ітерацій: {iterations} | Помилок: {errors}")
    print(f"  Час (мс): avg={avg:.3f}  min={mn:.3f}  max={mx:.3f}")
    return {"method": "Pipe (Message Passing)", "avg_ms": avg, "min_ms": mn,
            "max_ms": mx, "errors": errors, "times": times}


def method_shared_file(iterations=ITERATIONS):
    print("\n[Метод 2] Shared File polling (крос-платформний Shared Memory)")

    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".bin")
    tmp.write(b'\x00' * 16)
    tmp.flush()
    tmp.close()
    shm_path = tmp.name

    proc = subprocess.Popen(
        ["node", NODE_LOGGER_FILE, shm_path],
        stderr=subprocess.PIPE,
    )
    time.sleep(0.4)  

    times, errors = [], 0

    for _ in range(iterations):
        number = random.randint(1, 1_000_000)
        packed = struct.pack("<Bq7x", 1, number)  

        t0 = time.perf_counter()

        with open(shm_path, "r+b") as f:
            f.write(packed)
            f.flush()
            os.fsync(f.fileno())

        deadline = time.perf_counter() + 2.0
        while True:
            with open(shm_path, "rb") as f:
                data = f.read(16)
            status = data[0]
            if status == 2:
                break
            if time.perf_counter() > deadline:
                errors += 1
                break
            time.sleep(0.0001)

        t1 = time.perf_counter()

        received = struct.unpack_from("<q", data, 1)[0]
        if received != number:
            errors += 1

        with open(shm_path, "r+b") as f:
            f.write(b'\x00')
            f.flush()

        times.append((t1 - t0) * 1000)

    with open(shm_path, "r+b") as f:
        f.write(struct.pack("<B", 255))
        f.flush()

    proc.wait(timeout=3)
    os.unlink(shm_path)

    avg, mn, mx = sum(times)/len(times), min(times), max(times)
    print(f"  Ітерацій: {iterations} | Помилок: {errors}")
    print(f"  Час (мс): avg={avg:.3f}  min={mn:.3f}  max={mx:.3f}")
    return {"method": "Shared File (Shared Mem)", "avg_ms": avg, "min_ms": mn,
            "max_ms": mx, "errors": errors, "times": times}


def method_socket(iterations=ITERATIONS):

    print("\n[Метод 3] TCP Socket (localhost:19876)")

    PORT = 19876
    proc = subprocess.Popen(
        ["node", NODE_LOGGER_SOCKET, str(PORT)],
        stderr=subprocess.PIPE,
    )
    time.sleep(0.6) 

    times, errors = [], 0

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect(("127.0.0.1", PORT))

    for _ in range(iterations):
        number = random.randint(1, 1_000_000)
        payload = json.dumps({"value": number}) + "\n"

        t0 = time.perf_counter()
        sock.sendall(payload.encode())

        data = b""
        while b"\n" not in data:
            chunk = sock.recv(256)
            if not chunk:
                break
            data += chunk
        t1 = time.perf_counter()

        try:
            resp = json.loads(data.decode().strip())
            if resp.get("value") != number:
                errors += 1
        except (json.JSONDecodeError, KeyError):
            errors += 1

        times.append((t1 - t0) * 1000)

    sock.close()
    proc.terminate()
    proc.wait(timeout=3)

    avg, mn, mx = sum(times)/len(times), min(times), max(times)
    print(f"  Ітерацій: {iterations} | Помилок: {errors}")
    print(f"  Час (мс): avg={avg:.3f}  min={mn:.3f}  max={mx:.3f}")
    return {"method": "TCP Socket", "avg_ms": avg, "min_ms": mn,
            "max_ms": mx, "errors": errors, "times": times}


def main():
    print("=" * 55)
    print("  ЗАДАЧА 2: Python <-> Node.js IPC — порівняння методів")
    print("=" * 55)

    results = [
        method_queue(),
        method_shared_file(),
        method_socket(),
    ]

    print(f"\n{'='*55}")
    print("  ПІДСУМОК")
    print(f"{'='*55}")
    print(f"  {'Метод':<26} {'avg (мс)':>9} {'min (мс)':>9} {'max (мс)':>9}")
    print(f"  {'-'*26}  {'-'*9}  {'-'*9}  {'-'*9}")
    for r in results:
        print(f"  {r['method']:<26} {r['avg_ms']:>9.3f} {r['min_ms']:>9.3f} {r['max_ms']:>9.3f}")

    return results


if __name__ == "__main__":
    main()