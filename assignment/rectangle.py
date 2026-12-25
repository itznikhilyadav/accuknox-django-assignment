class Rectangle:
    """
    Custom class (Topic: Custom Classes).

    >>> rect = Rectangle(10, 5)
    >>> list(rect)
    [{'length': 10}, {'width': 5}]

    Iterating yields {'length': <value>} first, then {'width': <value>}.
    A fresh iterator is returned on every iter() call, so a Rectangle can
    be iterated more than once.
    """

    def __init__(self, length: int, width: int):
        self.length = length
        self.width = width

    def __iter__(self):
        yield {"length": self.length}
        yield {"width": self.width}

    def __repr__(self):
        return f"Rectangle(length={self.length!r}, width={self.width!r})"
