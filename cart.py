from products import Product, InvalidPriceError


class InvalidQuantityError(Exception):
    """Raised when a quantity is zero or negative."""
    pass


class CartItem: 
    def __init__(self, product, quantity):
        self.product = product 
        self.quantity = quantity        # goes through the setter below

    @property               #encapsulation 
    def quantity(self):
        return self._quantity           #getter 

    @quantity.setter
    def quantity(self, value):
        if value <= 0:
            raise InvalidQuantityError("Quantity must be at least 1.")
        self._quantity = value

    def subtotal(self):
        return self.product.price * self.quantity 


class Cart:
    def __init__(self):
        self.items = [] 

    def add_item(self, product, quantity):
        item = CartItem(product, quantity)   # checks the quantity is at least 1
        product.check_stock(quantity)        # checks there is enough stock
        self.items.append(item)

    def grand_total(self):
        total = 0
        for item in self.items:
            total += item.subtotal()
        return total

    @property
    def item_count(self):
        """Total pieces in the cart (not just the number of different products)."""
        return sum(item.quantity for item in self.items)


# Tests
if __name__ == "__main__":
    cart = Cart()
    cart.add_item(Product("Rice", 55), 2)
    cart.add_item(Product("Soap", 30), 3)
    print("Grand total:", cart.grand_total())

    try:
        cart.add_item(Product("Candy", 5), 0)
    except InvalidQuantityError as error:
        print("Error:", error)