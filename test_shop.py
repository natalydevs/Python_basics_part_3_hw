"""
Протестируйте классы из модуля models.py
"""
import pytest

from models import Product, Cart


@pytest.fixture
def product():
    return Product("book", 100, "This is a book", 1000)


@pytest.fixture
def cart():
    return Cart()


class TestProducts:
    """
    Тестовый класс для проверки класса Product
    """

    def test_product_check_quantity(self, product):
        assert product.check_quantity(500) is True
        assert product.check_quantity(1000) is True
        assert product.check_quantity(1001) is False
        assert product.check_quantity(0) is True

    def test_product_buy(self, product):
        initial_quantity = product.quantity
        product.buy(300)
        assert product.quantity == initial_quantity - 300

    def test_product_buy_more_than_available(self, product):
        with pytest.raises(ValueError, match="Недостаточно товара на складе"):
            product.buy(1001)


class TestCart:
    """
    Тестовый класс для проверки класса Cart
    """

    def test_add_product_new(self, cart, product):
        cart.add_product(product, 5)
        assert cart.products[product] == 5

    def test_add_product_existing(self, cart, product):
        cart.add_product(product, 5)
        cart.add_product(product, 3)
        assert cart.products[product] == 8

    def test_add_product_negative_or_zero(self, cart, product):
        with pytest.raises(ValueError, match="Количество товара для добавления в корзину должно быть положительным"):
            cart.add_product(product, 0)
        assert product not in cart.products

        with pytest.raises(ValueError, match="Количество товара для добавления в корзину должно быть положительным"):
            cart.add_product(product, -1)
        assert product not in cart.products

    def test_remove_product_partial(self, cart, product):
        cart.add_product(product, 10)
        cart.remove_product(product, 4)
        assert cart.products[product] == 6

    def test_remove_product_all(self, cart, product):
        cart.add_product(product, 10)
        cart.remove_product(product)
        assert product not in cart.products

    def test_remove_product_more_than_available(self, cart, product):
        cart.add_product(product, 10)
        cart.remove_product(product, 15)
        assert product not in cart.products

    def test_remove_product_not_in_cart(self, cart, product):
        cart.remove_product(product)
        assert product not in cart.products

    def test_clear(self, cart, product):
        cart.add_product(product, 5)
        cart.clear()
        assert len(cart.products) == 0

    def test_get_total_price_empty(self, cart):
        assert cart.get_total_price() == 0.0

    def test_get_total_price(self, cart, product):
        cart.add_product(product, 3)
        assert cart.get_total_price() == 3 * product.price

    def test_buy_success(self, cart, product):
        cart.add_product(product, 200)
        cart.buy()
        assert product.quantity == 800
        assert len(cart.products) == 0

    def test_buy_not_enough_quantity(self, cart, product):
        cart.add_product(product, 1001)
        with pytest.raises(ValueError, match="Недостаточно товара на складе"):
            cart.buy()

def test_product_buy_returns_total(product):
    total = product.buy(8)
    assert total == 800

def test_cart_buy_atomicity_multiple_products():
    cart = Cart()
    p1 = Product("book", 10.0, "This is a book", 5)
    p2 = Product("pencil", 1.0, "This is a pencil", 1)
    cart.add_product(p1, 3)  # хватает
    cart.add_product(p2, 2)  # не хватает

    with pytest.raises(ValueError):
         cart.buy()

    # Проверяем остатки на складе и в корзине
    assert p1.quantity == 5
    assert p2.quantity == 1
    assert cart.products[p1] == 3
    assert cart.products[p2] == 2
