"""Stock reservations. Called from several API worker processes at once."""


class OutOfStock(Exception):
    pass


def reserve(conn, item_id: int, qty: int) -> None:
    """Take qty units of an item out of stock, or raise OutOfStock."""
    cur = conn.execute(
        "UPDATE stock SET qty = qty - ? WHERE id = ? AND qty >= ?",
        (qty, item_id, qty),
    )
    if cur.rowcount == 0:
        raise OutOfStock(item_id)
    conn.commit()
