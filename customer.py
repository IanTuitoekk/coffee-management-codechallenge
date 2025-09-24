from order import Order

class Customer:
    all_customers = []

    def __init__(self, name):
        if not isinstance(name, str):
            raise Exception("Name must be a string")
        if len(name) < 1 or len(name) > 15:
            raise Exception("Name must be between 1 and 15 characters")

        self._name = name
        Customer.all_customers.append(self)

    @property
    def name(self):
        return self._name

    def orders(self):
        return [order for order in Order.all_orders if order.customer == self]

    def coffees(self):
        return list({order.coffee for order in self.orders()})

    def create_order(self, coffee, price):
        return Order(self, coffee, price)

    @classmethod
    def most_aficionado(cls, coffee):
        """Return the customer who spent the most on a given coffee"""
        top_customer = None
        max_spent = 0
        for customer in cls.all_customers:
            spent = sum(order.price for order in customer.orders() if order.coffee == coffee)
            if spent > max_spent:
                max_spent = spent
                top_customer = customer
        return top_customer
