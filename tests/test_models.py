import pytest

from coffee import Coffee
from customer import Customer
from order import Order


@pytest.fixture(autouse=True)
def clean_state():
    """Ensure class-level registries are cleared between tests."""
    Coffee.all_coffees.clear()
    Customer.all_customers.clear()
    Order.all_orders.clear()
    yield
    Coffee.all_coffees.clear()
    Customer.all_customers.clear()
    Order.all_orders.clear()


class TestOrder:
    def test_valid_order_creation(self):
        c = Customer("Ann")
        cf = Coffee("Latte")
        o = Order(c, cf, 4)

        assert o.customer is c
        assert o.coffee is cf
        assert isinstance(o.price, float)
        assert o.price == 4.0
        assert Order.all_orders == [o]

    def test_invalid_customer_type(self):
        cf = Coffee("Mocha")
        with pytest.raises(Exception):
            Order("not-a-customer", cf, 3)

    def test_invalid_coffee_type(self):
        c = Customer("Bob")
        with pytest.raises(Exception):
            Order(c, "not-a-coffee", 3)

    def test_invalid_price_type(self):
        c = Customer("Bob")
        cf = Coffee("Mocha")
        with pytest.raises(Exception):
            Order(c, cf, "3.50")

    def test_price_bounds(self):
        c = Customer("Bob")
        cf = Coffee("Cortado")
        o1 = Order(c, cf, 1.0)  # inclusive lower bound
        o2 = Order(c, cf, 10.0)  # inclusive upper bound
        assert o1.price == 1.0
        assert o2.price == 10.0

    def test_price_out_of_bounds(self):
        c = Customer("Bob")
        cf = Coffee("Cortado")
        with pytest.raises(Exception):
            Order(c, cf, 0.99)
        with pytest.raises(Exception):
            Order(c, cf, 10.01)

    def test_price_property_is_read_only(self):
        c = Customer("Eve")
        cf = Coffee("Flat White")
        o = Order(c, cf, 5)
        with pytest.raises(AttributeError):
            o.price = 6.0


class TestCustomer:
    def test_customer_name_validation_and_registry(self):
        with pytest.raises(Exception):
            Customer(123)  # not a string
        with pytest.raises(Exception):
            Customer("")  # too short
        with pytest.raises(Exception):
            Customer("x" * 16)  # too long

        c1 = Customer("A")  # min length
        c2 = Customer("x" * 15)  # max length
        assert c1.name == "A"
        assert c2.name == "x" * 15
        assert Customer.all_customers == [c1, c2]

    def test_customer_name_is_read_only(self):
        c = Customer("Charlie")
        with pytest.raises(AttributeError):
            c.name = "New Name"

    def test_orders_coffees_and_create_order(self):
        c = Customer("Alice")
        cf1 = Coffee("Latte")
        cf2 = Coffee("Mocha")

        # initially empty
        assert c.orders() == []
        assert c.coffees() == []

        o1 = c.create_order(cf1, 3)
        o2 = c.create_order(cf2, 4.5)
        o3 = c.create_order(cf1, 5.25)  # repeat coffee

        assert isinstance(o1, Order)
        assert o1.customer is c and o1.coffee is cf1

        assert c.orders() == [o1, o2, o3]

        coffees = c.coffees()
        assert set(coffees) == {cf1, cf2}
        assert len(coffees) == 2  # unique coffees only


class TestCoffee:
    def test_coffee_name_validation_and_registry(self):
        with pytest.raises(Exception):
            Coffee(123)  # not a string
        with pytest.raises(Exception):
            Coffee("ab")  # too short

        cf = Coffee("Espresso")
        assert cf.name == "Espresso"
        assert Coffee.all_coffees == [cf]

    def test_coffee_name_is_read_only(self):
        cf = Coffee("Cappuccino")
        with pytest.raises(AttributeError):
            cf.name = "Flat White"

    def test_orders_customers_num_orders_and_average_price(self):
        cf = Coffee("Americano")
        c1 = Customer("A")
        c2 = Customer("B")

        # initially empty
        assert cf.orders() == []
        assert cf.customers() == []
        assert cf.num_orders() == 0
        assert cf.average_price() == 0

        o1 = Order(c1, cf, 3.0)
        o2 = Order(c2, cf, 5)
        o3 = Order(c1, cf, 7.0)

        assert cf.orders() == [o1, o2, o3]
        assert set(cf.customers()) == {c1, c2}
        assert cf.num_orders() == 3
        assert cf.average_price() == pytest.approx((3.0 + 5.0 + 7.0) / 3)
