"""Reads the orders in samples/orders and writes them into orders.csv, for our warehouse.

uv run python -m warmups.orders (reads the orders)
uv run python -m warmups.orders check (how often is it right?)
"""

import csv
import json
import sys
import time
from pathlib import Path

import anthropic
from dotenv import load_dotenv
from pydantic import BaseModel

load_dotenv()
ORDERS, TABLE = Path("samples/orders"), Path("orders.csv")
CATALOG, LABELS = Path("samples/catalog.json"), Path("samples/order_labels.json")
RULES = """You read orders for our warehouse. Which company orders, which item do they
want, and how many? For the item, use the number from our catalog."""
client = anthropic.Anthropic(timeout=60)


class Order(BaseModel):
    customer: str
    item: str | None
    quantity: int


CARD = {
    "name": "item_number",
    "description": "Finds the number of an item in our catalog, for example of a desk lamp.",
    "input_schema": {
        "type": "object",
        "properties": {"item": {"type": "string"}},
        "required": ["item"],
    },
}


def item_number(item: str) -> str:
    return json.loads(CATALOG.read_text())[item]


def run(call) -> dict:
    return {"type": "tool_result", "tool_use_id": call.id, "content": item_number(**call.input)}


def ask(messages: list) -> anthropic.types.Message:
    form = {"type": "json_schema", "schema": anthropic.transform_schema(Order)}
    while True:
        try:
            return client.messages.create(
                model="claude-haiku-5-5",
                max_tokens=4000,
                messages=messages,
                tools=[CARD],
                output_config={"format": form},
            )
        except anthropic.APIError as problem:
            print(f"{type(problem).__name__}, trying again")
            time.sleep(2)


def read(order: str) -> Order:
    messages = [{"role": "user", "content": f"{RULES}\n\n{order}"}]
    while (reply := ask(messages)).stop_reason == "tool_use":
        results = [run(block) for block in reply.content if block.type == "tool_use"]
        messages += [{"role": "assistant", "content": reply.content}]
        messages += [{"role": "user", "content": results}]
    return Order.model_validate_json(next(b.text for b in reply.content if b.type == "text"))


def rows() -> list[dict]:
    if not TABLE.exists():
        return []
    with TABLE.open(newline="") as file:
        return list(csv.DictReader(file))


def main() -> None:
    new = not TABLE.exists()
    with TABLE.open("a", newline="") as file:
        table = csv.writer(file)
        if new:
            table.writerow(["file", "customer", "item", "quantity"])
        for order in sorted(ORDERS.glob("*.txt")):
            found = read(order.read_text())
            table.writerow([order.name, found.customer, found.item, found.quantity])
            print(f"{order.name}  {found.quantity} x {found.item} for {found.customer}")
    print(f"{len(rows())} orders are in {TABLE}.")


def check() -> None:
    labels, found = json.loads(LABELS.read_text()), rows()
    for field in ("customer", "item", "quantity"):
        right = sum(row[field] == str(labels[row["file"]][field] or "") for row in found)
        print(f"{field:9} {right} of {len(found)}")


if __name__ == "__main__":
    check() if sys.argv[1:] == ["check"] else main()
