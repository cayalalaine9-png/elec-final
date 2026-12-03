from barcodes import Barcode, UnknownBarcodeError


class InvalidPriceError(Exception):
    """Our own custom error, raised when a price is not valid."""
    pass


class OutOfStockError(Exception):
    """Raised when someone wants more of a product than is in stock."""
    pass


class Product:
    LOW_STOCK_LEVEL = 5

    def __init__(self, name, price, category="General", image="", stock=100, barcode=""):
        self.name = name
        self.category = category
        self.image = image
        self.barcode = barcode
        self.price = price          # this goes through the setter below
        self._stock = stock         # protected: changed only by reduce_stock()

    @property
    def price(self):
        return self._price          # reading the price

    @price.setter
    def price(self, value):
        if value <= 0:
            raise InvalidPriceError("Price must be greater than zero.")
        self._price = value         # saving the price

    @property
    def stock(self):
        return self._stock          # read-only from outside

    @property
    def in_stock(self):
        return self._stock > 0

    @property
    def is_low_stock(self):
        return 0 < self._stock <= self.LOW_STOCK_LEVEL

    def check_stock(self, quantity):
        """Raises OutOfStockError if there is not enough stock."""
        if quantity > self._stock:
            if self._stock == 0:
                raise OutOfStockError(f"{self.name} is out of stock.")
            raise OutOfStockError(f"Only {self._stock} {self.name} left in stock.")

    def reduce_stock(self, quantity):
        self.check_stock(quantity)  # never allow stock to go below zero
        self._stock -= quantity

    def show(self):
        print(f"{self.name} - P{self.price}")


_catalog = None


def get_catalog():
    """Builds the product list once, then reuses the same objects.
    That way stock changes are remembered while the server is running."""
    global _catalog
    if _catalog is None:
        _catalog = [
            Product("Rice (1 kg)", 55, "Pantry", "rice.jpg", 20, Barcode.make("200000000001")),
            Product("Instant Noodles", 15, "Pantry", "noodles.jpg", 30, Barcode.make("200000000002")),
            Product("Canned Sardines", 25, "Pantry", "sardines.jpg", 15, Barcode.make("200000000003")),
            Product("Bottled Water", 20, "Drinks", "water.jpg", 25, Barcode.make("200000000004")),
            Product("Iced Tea", 25, "Drinks", "iced-tea.jpg", 20, Barcode.make("200000000005")),
            Product("3-in-1 Coffee", 8, "Drinks", "coffee.jpg", 40, Barcode.make("200000000006")),
            Product("Crackers", 12, "Snacks", "crackers.jpg", 30, Barcode.make("200000000007")),
            Product("Potato Chips", 20, "Snacks", "chips.jpg", 25, Barcode.make("200000000008")),
            Product("Chocolate Bar", 18, "Snacks", "chocolate.jpg", 5, Barcode.make("200000000009")),
            Product("Soap", 30, "Personal Care", "soap.jpg", 20, Barcode.make("200000000010")),
            Product("Shampoo Sachet", 8, "Personal Care", "shampoo.jpg", 50, Barcode.make("200000000011")),
            Product("Toothpaste", 45, "Personal Care", "toothpaste.jpg", 12, Barcode.make("200000000012")),
        ]
    return _catalog


def find_product_by_barcode(code):
    """Returns (position, product) for a barcode, or raises an error."""
    code = Barcode.validate(code)       # raises InvalidBarcodeError if malformed
    for position, product in enumerate(get_catalog()):
        if product.barcode == code:
            return position, product
    raise UnknownBarcodeError(f"No product has the barcode {code}.")


# Test 1: a valid product
if __name__ == "__main__":
    rice = Product("Rice", 50)
    rice.show()

    # Test 2: an invalid product
    try:
        bad = Product("Candy", 0)
    except InvalidPriceError as error:
        print("Error:", error)