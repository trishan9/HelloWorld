import queue
import threading


def process(items, fn, workers):
    q, results, errors = queue.Queue(), {}, []
    for pair in enumerate(items):
        q.put(pair)
    count = q.qsize()
    q.shutdown()

    def work():
        while True:
            try:
                index, item = q.get()
            except queue.ShutDown:
                return
            try:
                results[index] = fn(item)
            except Exception as exc:
                errors.append(exc)
                q.shutdown(immediate=True)
                return

    threads = [threading.Thread(target=work) for _ in range(workers)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    if errors:
        raise errors[0]
    return [results[i] for i in range(count)]
