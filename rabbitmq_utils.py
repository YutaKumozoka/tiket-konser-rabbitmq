import pika
from config import RABBITMQ_HOST, RABBITMQ_PORT, RABBITMQ_QUEUE, PREFETCH_COUNT

class RabbitMQManager:
    @staticmethod
    def get_connection():
        return pika.BlockingConnection(
            pika.ConnectionParameters(host=RABBITMQ_HOST, port=RABBITMQ_PORT)
        )
    
    @staticmethod
    def declare_queue(channel):
        channel.queue_declare(queue=RABBITMQ_QUEUE, durable=True)
        channel.basic_qos(prefetch_count=PREFETCH_COUNT)
    
    @staticmethod
    def publish_message(user_id):
        conn = RabbitMQManager.get_connection()
        ch = conn.channel()
        RabbitMQManager.declare_queue(ch)   # deklarasi queue & qos
        ch.basic_publish(
            exchange='',
            routing_key=RABBITMQ_QUEUE,
            body=str(user_id),
            properties=pika.BasicProperties(delivery_mode=2)
        )
        conn.close()
    
    @staticmethod
    def purge_queue():
        conn = RabbitMQManager.get_connection()
        ch = conn.channel()
        # Harus deklarasi dulu agar queue ada, baru di-purge
        ch.queue_declare(queue=RABBITMQ_QUEUE, durable=True)
        ch.queue_purge(queue=RABBITMQ_QUEUE)
        conn.close()