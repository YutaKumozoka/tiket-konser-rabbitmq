import time
from stage1_race_condition import RaceConditionSimulation
from stage2_rabbitmq_solution import RabbitMQSafeSolution

def measure_performance(initial_tickets, total_requests):
    # Tahap 1
    race = RaceConditionSimulation(initial_tickets)
    res_race = race.run(total_requests)
    
    # Tahap 2
    safe = RabbitMQSafeSolution(initial_tickets)
    res_safe = safe.run(total_requests)
    
    return {
        'race': res_race,
        'safe': res_safe
    }