import time
from stage1_race_condition import RaceConditionSimulation
from stage2_rabbitmq_solution import RabbitMQSafeSolution

def main():
    STOK_AWAL = 100
    TOTAL_REQUEST = 500

    print("="*60)
    print("TAHAP 1: Race Condition (tanpa locking)")
    print("="*60)
    race = RaceConditionSimulation(STOK_AWAL)
    hasil_race = race.run(TOTAL_REQUEST)
    print(f"Sisa tiket : {hasil_race['sisa_tiket']}")
    print(f"Terjual    : {hasil_race['terjual']}")
    print(f"Waktu      : {hasil_race['waktu']:.4f} detik")
    if hasil_race['race_detected']:
        print("❌ RACE CONDITION TERDETEKSI!")
    else:
        print("⚠️ Mungkin masih inkonsistensi.")

    print("\n" + "="*60)
    print("TAHAP 2: Solusi RabbitMQ (prefetch_count=1)")
    print("="*60)
    safe = RabbitMQSafeSolution(STOK_AWAL)
    hasil_safe = safe.run(TOTAL_REQUEST)
    print(f"Sisa tiket : {hasil_safe['sisa_tiket']}")
    print(f"Terjual    : {hasil_safe['terjual']}")
    print(f"Waktu      : {hasil_safe['waktu']:.4f} detik")
    print("✅ Konsisten" if hasil_safe['konsisten'] else "❌ Tidak konsisten")

    print("\n" + "="*60)
    print("TAHAP 4: Analisis Performa")
    print("="*60)
    # Ulangi untuk pengukuran lebih akurat (tanpa output print dari consumer)
    # Sederhananya kita pakai data dari atas
    waktu_race = hasil_race['waktu']
    waktu_safe = hasil_safe['waktu']
    print(f"Tanpa pengaman   : {waktu_race:.4f} detik")
    print(f"Dengan RabbitMQ  : {waktu_safe:.4f} detik")
    overhead = ((waktu_safe - waktu_race) / waktu_race) * 100
    print(f"Overhead         : {overhead:.2f}% lebih lambat")
    print("\nOverhead disebabkan oleh koneksi RabbitMQ, serialisasi, dan antrean.")
    print("Namun krusial untuk menjamin mutual exclusion pada critical section.")
    print("\nCritical section: blok kode di dalam callback consumer yang mengakses self.sisa_tiket.")

if __name__ == "__main__":
    main()