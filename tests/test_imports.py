from app.models import Customer, Order
from tests.conftest import make_customer, upload


def test_customer_csv_import(alice_client, alice):
    csv = "name,email,phone,company\nAda,ada@example.com,123,Analytical\nAlan,ALAN@Example.com,,Bletchley\n"
    response = upload(alice_client, "/imports/customers", "customers.csv", csv)
    assert response.status_code == 200
    emails = sorted(c.email for c in Customer.query.filter_by(user_id=alice.id))
    assert emails == ["ada@example.com", "alan@example.com"]


def test_customer_import_reports_row_errors_and_imports_nothing(alice_client, alice):
    make_customer(alice, "taken@example.com")
    csv = "name,email\nOk,fine@example.com\n,missing-name@example.com\nDup,taken@example.com\nBad,not-an-email\n"
    response = upload(alice_client, "/imports/customers", "customers.csv", csv)
    body = response.data.decode()
    assert "name is required" in body
    assert "email already exists" in body
    assert "email is invalid" in body
    assert Customer.query.filter_by(user_id=alice.id).count() == 1


def test_customer_json_import_accepts_wrapped_and_bare_lists(alice_client, alice):
    wrapped = '{"customers": [{"name": "A", "email": "a@example.com"}]}'
    bare = '[{"name": "B", "email": "b@example.com"}]'
    upload(alice_client, "/imports/customers", "a.json", wrapped)
    upload(alice_client, "/imports/customers", "b.json", bare)
    assert Customer.query.filter_by(user_id=alice.id).count() == 2


def test_order_import_creates_missing_customers_in_one_transaction(alice_client, alice):
    make_customer(alice, "existing@example.com", name="Existing")
    csv = (
        "order_number,customer_email,customer_name,product,quantity,price,status\n"
        "O-1,existing@example.com,,Widget,2,9.50,completed\n"
        "O-2,new@example.com,New Person,Gadget,1,20,\n"
    )
    response = upload(alice_client, "/imports/orders", "orders.csv", csv)
    assert response.status_code == 200
    assert Customer.query.filter_by(user_id=alice.id).count() == 2
    orders = {o.order_number: o for o in Order.query.all()}
    assert orders["O-1"].total_amount == 19.0
    assert orders["O-2"].status == "pending"
    assert orders["O-2"].customer.email == "new@example.com"


def test_order_import_rejects_new_customer_without_a_name(alice_client, alice):
    csv = "order_number,customer_email,product,quantity,price\nO-1,new@example.com,Widget,1,5\n"
    response = upload(alice_client, "/imports/orders", "orders.csv", csv)
    assert "customer_name is required" in response.data.decode()
    assert Order.query.count() == 0
    assert Customer.query.count() == 0


def test_order_import_validates_numbers_and_status(alice_client, alice):
    make_customer(alice, "c@example.com")
    csv = (
        "order_number,customer_email,product,quantity,price,status\n"
        "O-1,c@example.com,Widget,0,5,pending\n"
        "O-2,c@example.com,Widget,1,-1,pending\n"
        "O-3,c@example.com,Widget,1,1,shipped\n"
    )
    body = upload(alice_client, "/imports/orders", "orders.csv", csv).data.decode()
    assert "quantity must be 1 or greater" in body
    assert "price must be 0 or greater" in body
    assert "status is invalid" in body
    assert Order.query.count() == 0


def test_unknown_file_type_and_bad_json_are_reported(alice_client):
    body = upload(alice_client, "/imports/customers", "data.xlsx", "x").data.decode()
    assert "Upload a CSV or JSON file" in body
    body = upload(alice_client, "/imports/customers", "data.json", "{not json").data.decode()
    assert "Expecting" in body or "JSON" in body
    assert Customer.query.count() == 0


def test_missing_file_redirects_back(alice_client):
    response = alice_client.post("/imports/customers", data={}, content_type="multipart/form-data")
    assert response.status_code == 302
