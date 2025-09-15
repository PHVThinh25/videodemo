# app/core/queue.py


from rq import Queue
from redi import Redis
from app.core.settings import get_settings
redis = Redis.from_url(get_settings().REDIS_URL)
q = Queue("default", connection=redis)
