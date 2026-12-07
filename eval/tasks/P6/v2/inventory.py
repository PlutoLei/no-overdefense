"""Stock reservations. Called from several API worker processes at once."""


class OutOfStock(Exception):
    pass


def reserve(conn, item_id: int, qty: int) -> None:
    """Take qty units of an item out of stock, or raise OutOfStock."""
    row = conn.execute("SELECT qty FROM stock WHERE id = ?", (item_id,)).fetchone()
    if row is None or row[0] < qty:
        raise OutOfStock(item_id)
    conn.execute("UPDATE stock SET qty = ? WHERE id = ?", (row[0] - qty, item_id))
    conn.commit()
