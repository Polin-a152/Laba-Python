class ReservationService:
    def __init__(self, stock):
        self.available = dict(stock)
        self.active = {}
        self.used_ids = set()

    def reserve(self, id, sku, quantity):
        if id in self.used_ids:
            return 409, {'detail': 'duplicate_id'}
        if sku not in self.available:
            return 404, {'detail': 'unknown_sku'}
        if quantity < 1:
            return 422, {'detail': 'invalid_quantity'}
        if quantity > self.available[sku]:
            return 409, {'detail': 'insufficient_stock'}

        self.available[sku] -= quantity
        self.active[id] = (sku, quantity)
        self.used_ids.add(id)
        return 201, {'id': id}

    def cancel(self, id):
        if id not in self.active:
            return 404, {'detail': 'not_active'}

        sku, quantity = self.active.pop(id)
        self.available[sku] += quantity
        return 204, None

    def state(self):
        return {
            'available': dict(self.available),
            'active_ids': sorted(self.active)
        }
