values = [2, 0, 6, 3, 1, 6, 3, 1]
print(len(values))

class ListNode:
    def __init__(self, x: int) -> None:
        self.val = x
        self.next: ListNode | None = None

head: ListNode | None = None
tail: ListNode | None = None

for item in values:
    node = ListNode(item)
    if head is None:
        head = node
    if tail is not None:
        tail.next = node
    tail = node

current = head
while current is not None:
    print(current.val, end=" -> " if current.next is not None else "\n")
    current = current.next