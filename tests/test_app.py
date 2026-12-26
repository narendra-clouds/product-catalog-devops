import app as api

client = api.app.test_client()

def test_health():
    res = client.get("/health")
    assert res.status_code == 200

def test_add_product_without_price():
    res = client.post("/api/products", json={"name": "Mouse"})
    assert res.status_code == 400

def test_list_products(monkeypatch):
    fake = [{"id": 1, "name": "Keyboard"}]
    monkeypatch.setattr(api, "run", lambda sql, args=None: (fake, 0, 1))
    res = client.get("/api/products")
    assert res.get_json() == fake
