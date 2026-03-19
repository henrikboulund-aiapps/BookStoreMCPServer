import asyncio

from fastmcp import FastMCP
from pydantic import BaseModel

mcp = FastMCP("BookStore")

# In-memory book database
books: dict[int, dict] = {
    1: {"id": 1, "title": "The Pragmatic Programmer", "author": "David Thomas", "price": 49.99, "stock": 5},
    2: {"id": 2, "title": "Clean Code", "author": "Robert C. Martin", "price": 39.99, "stock": 3},
    3: {"id": 3, "title": "Design Patterns", "author": "Gang of Four", "price": 54.99, "stock": 8},
}

next_id = 4


class Book(BaseModel):
    title: str
    author: str
    price: float
    stock: int = 0



async def ask_human(prompt: str) -> bool:
    """Pause the tool and ask for yes/no confirmation in the server terminal."""
    # run_in_executor keeps the async event loop unblocked while waiting for input
    answer = await asyncio.to_thread(input, f"\n[HITL] {prompt} (y/n): ")
    return answer.strip().lower() in ("y", "yes")


@mcp.tool()
def list_books() -> list[dict]:
    """List all books available in the bookstore."""
    return list(books.values())


@mcp.tool()
def get_book(book_id: int) -> dict | str:
    """Get details for a specific book by its ID."""
    if book_id not in books:
        return f"Book with id {book_id} not found."
    return books[book_id]


@mcp.tool()
async def add_book(title: str, author: str, price: float, stock: int = 0) -> dict | str:
    """Add a new book to the bookstore. Requires human confirmation before saving."""
    global next_id

    # HITL: pause and ask the operator in the server terminal
    if not await ask_human(f"Add '{title}' by {author} at ${price:.2f} (stock: {stock})?"):
        return "Operation cancelled by user."

    book = {"id": next_id, "title": title, "author": author, "price": price, "stock": stock}
    books[next_id] = book
    next_id += 1
    return book


@mcp.tool()
async def update_stock(book_id: int, quantity: int) -> dict | str:
    """Update the stock quantity for a book. Use negative quantity to reduce stock. Requires human confirmation."""
    if book_id not in books:
        return f"Book with id {book_id} not found."

    new_stock = books[book_id]["stock"] + quantity
    if new_stock < 0:
        return f"Insufficient stock. Current stock: {books[book_id]['stock']}."

    direction = "+" if quantity >= 0 else ""
    title = books[book_id]["title"]

    # HITL: pause and ask the operator in the server terminal
    if not await ask_human(f"Update stock for '{title}': {books[book_id]['stock']} → {new_stock} ({direction}{quantity})?"):
        return "Operation cancelled by user."

    books[book_id]["stock"] = new_stock
    return books[book_id]


@mcp.tool()
def search_books(query: str) -> list[dict]:
    """Search for books by title or author (case-insensitive)."""
    query_lower = query.lower()
    return [
        book for book in books.values()
        if query_lower in book["title"].lower() or query_lower in book["author"].lower()
    ]


@mcp.tool()
async def remove_book(book_id: int) -> str:
    """Remove a book from the bookstore by its ID. Requires human confirmation."""
    if book_id not in books:
        return f"Book with id {book_id} not found."

    title = books[book_id]["title"]

    # HITL: pause and ask the operator in the server terminal
    if not await ask_human(f"Permanently remove '{title}' (id={book_id})?"):
        return "Operation cancelled by user."

    del books[book_id]
    return f"Book '{title}' (id={book_id}) has been removed."


if __name__ == "__main__":
    mcp.run(transport="http", host="127.0.0.1", port=8000)