"""Hand-written variants, not AI-generated outcomes."""
class Original:
    def __init__(self): self.orders = set()
    def complete_order(self, order_id): self.orders.add(order_id)
    def get_score(self): return len(self.orders)

class Rewritten:
    def __init__(self): self.orders = {}
    def complete_order(self, order_id): self.orders[order_id] = True
    def get_score(self): return sum(self.orders.values())

class Regressed:
    def __init__(self): self.orders = []
    def complete_order(self, order_id): self.orders.append(order_id)
    def get_score(self): return len(self.orders)
