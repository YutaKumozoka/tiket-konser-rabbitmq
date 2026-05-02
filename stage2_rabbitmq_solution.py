import threading
import time
import pika
from config import RABBITMQ_QUEUE
from rabbitmq_utils import RabbitMQManager

class RabbitMQSafeSolution:
    def __init__(self, initial_tickets):
        self.sisa_tiket = initial_tickets
        self.terjual = 0
        self.processed_count = 0
        self.total_requests = 0
        self.done_event = threading.Event()
        self.lock = threading.Lock()

    def start_consumer(self):
        connection = RabbitMQManager.get_connection()
        channel = connection.channel()
        RabbitMQManager.declare_queue(channel)

        def callback(ch, method, properties, body):
            user_id = int(body.decode())
            # CRITICAL SECTION (diamankan oleh prefetch_count=1)
            if self.sisa_tiket > 0:
                time.sleep(0.0001)
                self.sisa_tiket -= 1
                self.terjual += 1
                status = "BERHASIL"
            else:
                status = "GAGAL (stok habis)"
            
            with self.lock:
                self.processed_count += 1
                cnt = self.processed_count
            
            print(f"  [Consumer] User {user_id} -> {status}. Sisa: {self.sisa_tiket}")
            ch.basic_ack(delivery_tag=method.delivery_tag)
            if cnt >= self.total_requests:
                self.done_event.set()

        channel.basic_consume(queue=RABBITMQ_QUEUE, on_message_callback=callback)
        print(" [*] Consumer ready...")
        channel.start_consuming()

    def run(self, total_requests):
        self.total_requests = total_requests
        RabbitMQManager.purge_queue()
        consumer_thread = threading.Thread(target=self.start_consumer, daemon=True)
        consumer_thread.start()
        time.sleep(0.5)
        pub_threads = []
        start = time.perf_counter()
        for i in range(total_requests):
            t = threading.Thread(target=RabbitMQManager.publish_message, args=(i,))
            pub_threads.append(t)
            t.start()
        for t in pub_threads:
            t.join()
        self.done_event.wait(timeout=30)
        end = time.perf_counter()
        return {
            'sisa_tiket': self.sisa_tiket,
            'terjual': self.terjual,
            'total_diproses': self.processed_count,
            'waktu': end - start,
            'konsisten': self.sisa_tiket >= 0 and self.terjual + self.sisa_tiket == total_requests
        }