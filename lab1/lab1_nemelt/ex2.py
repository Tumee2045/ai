from collections import deque

def sorted_insert(queue, value):
    queue.append(value)
    queue = deque(sorted(queue))
    return queue


q = deque()
q = sorted_insert(q, 5)
q = sorted_insert(q, 2)
q = sorted_insert(q, 8)
q = sorted_insert(q, 1)

print(q)
