from tests.conftest import make_customer, make_order


def test_dashboard_totals_only_count_the_current_user(alice_client, alice, bob):
    mine = make_customer(alice, "mine@example.com", name="Mine")
    make_order(mine, "A-1", price=10, quantity=2, status="completed")
    make_order(mine, "A-2", price=5, quantity=1, status="pending")
    theirs = make_customer(bob, "theirs@example.com", name="Theirs")
    make_order(theirs, "B-1", price=1000, quantity=1, status="completed")

    page = alice_client.get("/dashboard").data.decode()
    assert "Mine" in page
    assert "Theirs" not in page
    assert "1,000" not in page and "1000" not in page


def test_dashboard_renders_with_no_data(alice_client):
    assert alice_client.get("/dashboard").status_code == 200
