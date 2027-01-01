import json
import os

import redis

r = redis.Redis (
    host=os.getenv("REDIS_HOST", "localhost"),
    port=int(os.getenv("REDIS_PORT", "6379")),
    decode_responses=True,
    socket_timeout=10
    )


def process_order(order):
    order["status"] = "confirmed"
    return order


def main():
    print("worker started", flush=True)
    while True:
        item = r.brpop("orders", timeout=5)
        if item is None:
            continue
        _, raw = item
        order = process_order(json.loads(raw))
        r.hset("confirmed_orders", order["order_id"], json.dumps(order))
        print(f"processed {order['order_id']}", flush=True)


if __name__ == "__main__":
    main()