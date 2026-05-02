import threading
import time

class RaceConditionSimulation:
    def __init__(self, initial_tickets):
        self.sisa_tiket = initial_tickets
        self.terjual = 0

    def beli_tanpa_lock(self, user_id):
        if self.sisa_tiket > 0:
            time.sleep(0.0001)
            self.sisa_tiket -= 1
            self.terjual += 1
            return True
        return False

    def run(self, total_requests):
        threads = []
        results = [False] * total_requests
        def target(i):
            results[i] = self.beli_tanpa_lock(i)
        start = time.perf_counter()
        for i in range(total_requests):
            t = threading.Thread(target=target, args=(i,))
            threads.append(t)
            t.start()
        for t in threads:
            t.join()
        end = time.perf_counter()
        return {
            'sisa_tiket': self.sisa_tiket,
            'terjual': self.terjual,
            'total_diproses': sum(results),
            'waktu': end - start,
            'race_detected': self.sisa_tiket < 0 or self.terjual > self.sisa_tiket + self.terjual
        }