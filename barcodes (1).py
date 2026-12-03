class InvalidBarcodeError(Exception):
    """Raised when a barcode is not 13 digits or has a wrong check digit."""
    pass


class UnknownBarcodeError(Exception):
    """Raised when a valid barcode does not belong to any product."""
    pass


class Barcode:
    LENGTH = 13

    @staticmethod
    def check_digit(first_twelve):
        """EAN-13 rule: digits in odd positions count once, even positions count
        three times. The check digit tops the total up to the next multiple of 10."""
        total = 0
        for position, digit in enumerate(first_twelve):
            weight = 1 if position % 2 == 0 else 3
            total += int(digit) * weight
        return (10 - total % 10) % 10

    @classmethod
    def make(cls, first_twelve):
        """Builds a full 13-digit barcode from the first 12 digits."""
        return first_twelve + str(cls.check_digit(first_twelve))

    @classmethod
    def validate(cls, code):
        """Returns the cleaned code, or raises InvalidBarcodeError."""
        code = code.strip()
        if not (code.isascii() and code.isdigit() and len(code) == cls.LENGTH):
            raise InvalidBarcodeError("Barcode must be exactly 13 digits.")
        if cls.check_digit(code[:12]) != int(code[12]):
            raise InvalidBarcodeError("Barcode check digit is wrong.")
        return code


class BarcodeGenerator:
    """Draws an EAN-13 barcode as an SVG picture."""

    # Pattern for each digit 0-9 when it sits in the left half ("L" style).
    # The other two styles are worked out from these in _pattern().
    L_CODES = ["0001101", "0011001", "0010011", "0111101", "0100011",
               "0110001", "0101111", "0111011", "0110111", "0001011"]

    # Which style (L or G) each of the six left-half digits uses.
    # It depends on the first digit of the code.
    PARITY = ["LLLLLL", "LLGLGG", "LLGGLG", "LLGGGL", "LGLLGG",
              "LGGLLG", "LGGGLL", "LGLGLG", "LGLGGL", "LGGLGL"]

    @classmethod
    def _pattern(cls, digit, style):
        left = cls.L_CODES[digit]
        if style == "L":
            return left
        right = "".join("1" if bit == "0" else "0" for bit in left)  # R style: opposite of L
        if style == "R":
            return right
        return right[::-1]                                            # G style: R backwards

    @classmethod
    def bits(cls, code):
        """Turns a valid 13-digit code into 95 bits (1 = black bar, 0 = white space)."""
        code = Barcode.validate(code)               # raises InvalidBarcodeError if bad
        parity = cls.PARITY[int(code[0])]
        bits = "101"                                # start guard
        for digit, style in zip(code[1:7], parity): # left half
            bits += cls._pattern(int(digit), style)
        bits += "01010"                             # middle guard
        for digit in code[7:]:                      # right half, includes the check digit
            bits += cls._pattern(int(digit), "R")
        bits += "101"                               # end guard
        return bits

    @classmethod
    def svg(cls, code, module=2, height=60):
        """Returns the barcode as SVG text, ready to place on a page."""
        bits = cls.bits(code)
        quiet = 9                                   # blank margin on each side
        width = (len(bits) + 2 * quiet) * module

        bars = []
        position = 0
        while position < len(bits):
            if bits[position] == "1":
                start = position
                while position < len(bits) and bits[position] == "1":
                    position += 1
                bars.append(
                    f'<rect x="{(quiet + start) * module}" y="0" '
                    f'width="{(position - start) * module}" height="{height}"/>'
                )
            else:
                position += 1

        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
            f'width="100%" role="img" aria-label="Barcode {code}">'
            f'<rect width="{width}" height="{height}" fill="#fff"/>'
            f'<g fill="#000">{"".join(bars)}</g></svg>'
        )