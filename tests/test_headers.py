def test_every_response_carries_the_security_headers(client):
    response = client.get("/")
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert response.headers["Referrer-Policy"] == "strict-origin-when-cross-origin"
    assert "Strict-Transport-Security" not in response.headers


def test_unknown_page_renders_the_error_template(client):
    response = client.get("/no-such-page")
    assert response.status_code == 404
    assert "There is no page at that address." in response.get_data(as_text=True)


def test_stylesheets_are_linked_with_a_content_hash(client):
    html = client.get("/").get_data(as_text=True)
    assert "/static/styles.css?v=" in html
    assert "/static/tokens.css?v=" in html
