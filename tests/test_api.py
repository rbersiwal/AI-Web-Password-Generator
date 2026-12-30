def test_health(client):
    assert client.get("/api/health").json["status"] == "ok"

def test_register_login_and_save(client):
    response = client.post("/api/register", json={"username":"tester","password":"correct-horse"})
    assert response.status_code == 201
    assert client.post("/api/login", json={"username":"tester","password":"correct-horse"}).status_code == 200
    saved = client.post("/api/passwords", json={"label":"Email","password":"A-Strong-Password!123"})
    assert saved.status_code == 201
    items = client.get("/api/passwords").json["passwords"]
    assert items[0]["password"] == "A-Strong-Password!123"
    assert client.delete(f"/api/passwords/{items[0]['id']}").status_code == 200

def test_duplicate_user(client):
    payload = {"username":"tester","password":"correct-horse"}
    assert client.post("/api/register", json=payload).status_code == 201
    assert client.post("/api/register", json=payload).status_code == 409

def test_generator_constraints(client):
    result = client.post("/api/generate", json={"length":20,"uppercase":True,"lowercase":False,"numbers":True,"symbols":False})
    assert result.status_code == 200
    password = result.json["password"]
    assert len(password) == 20 and any(c.isupper() for c in password) and any(c.isdigit() for c in password)

def test_generator_validation(client):
    assert client.post("/api/generate", json={"length":4}).status_code == 400
    assert client.post("/api/generate", json={"length":12,"uppercase":False,"lowercase":False,"numbers":False,"symbols":False}).status_code == 400

def test_memorable_fallback(client):
    result = client.post("/api/generate/memorable", json={"preferences":"space"})
    assert result.status_code == 200
    assert len(result.json["password"]) >= 12
