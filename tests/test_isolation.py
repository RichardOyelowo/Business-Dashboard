"""Every customer and order belongs to one user. Other users must get 404, not 403,
so the existence of the record is not confirmed."""
from app.extensions import db
from app.models import Customer, Order
from tests.conftest import login, make_customer, make_order


def test_customer_list_shows_only_own_customers(alice_client, alice, bob):
    make_customer(alice, "mine@example.com", name="Alice Customer")
    make_customer(bob, "theirs@example.com", name="Bob Customer")
    page = alice_client.get("/customers/").data.decode()
    assert "Alice Customer" in page
    assert "Bob Customer" not in page


def test_cannot_open_edit_or_delete_another_users_customer(alice_client, bob):
    other = make_customer(bob, "theirs@example.com")
    assert alice_client.get(f"/customers/{other.id}/edit").status_code == 404
    assert alice_client.post(f"/customers/{other.id}/delete").status_code == 404
    assert db.session.get(Customer, other.id) is not None


def test_cannot_touch_another_users_order(alice_client, bob):
    other = make_order(make_customer(bob, "theirs@example.com"), "B-1")
    assert alice_client.get(f"/orders/{other.id}/edit").status_code == 404
    assert alice_client.post(f"/orders/{other.id}/delete").status_code == 404
    assert db.session.get(Order, other.id) is not None


def test_order_form_only_offers_own_customers(alice_client, alice, bob):
    mine = make_customer(alice, "mine@example.com")
    theirs = make_customer(bob, "theirs@example.com")
    response = alice_client.post("/orders/new", data={
        "order_number": "A-1", "customer_id": theirs.id, "product": "Widget",
        "quantity": 1, "price": 5, "status": "pending",
    })
    assert response.status_code == 200
    assert Order.query.count() == 0

    response = alice_client.post("/orders/new", data={
        "order_number": "A-1", "customer_id": mine.id, "product": "Widget",
        "quantity": 1, "price": 5, "status": "pending",
    })
    assert response.status_code == 302
    assert Order.query.one().customer_id == mine.id


def test_same_order_number_for_two_users_does_not_crash(client, alice, bob):
    """order_number is unique across the whole table, but the form only checks
    the current user's orders. The second insert must fail gracefully."""
    make_order(make_customer(bob, "theirs@example.com"), "SHARED-1")
    mine = make_customer(alice, "mine@example.com")
    login(client, alice.email)
    response = client.post("/orders/new", data={
        "order_number": "SHARED-1", "customer_id": mine.id, "product": "Widget",
        "quantity": 1, "price": 5, "status": "pending",
    })
    assert response.status_code == 200
    assert Order.query.count() == 1


def test_customer_with_orders_cannot_be_deleted(alice_client, alice):
    customer = make_customer(alice, "mine@example.com")
    make_order(customer, "A-1")
    response = alice_client.post(f"/customers/{customer.id}/delete")
    assert response.status_code == 302
    assert db.session.get(Customer, customer.id) is not None
