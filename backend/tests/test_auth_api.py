"""Authentication API integration against isolated SQLite and a Redis command fake."""

from app.services.auth_redis_service import MAX_LOGIN_FAILURES

REGISTER = "/api/v1/auth/register"
LOGIN = "/api/v1/auth/login"
ME = "/api/v1/auth/me"
LOGOUT = "/api/v1/auth/logout"


def _assert_documented_error(client, response, status, code):
    assert response.status_code == status
    body = response.json()
    assert body["code"] == code
    assert body["data"] is None

    schema = client.get("/openapi.json").json()
    operation = schema["paths"][response.request.url.path]["post"]
    media = operation["responses"][str(status)]["content"]["application/json"]
    name = media["schema"]["$ref"].split("/")[-1]
    model = schema["components"]["schemas"][name]
    assert set(model.get("required", [])) == body.keys() == {"code", "message", "data"}
    fields = model["properties"]
    assert fields["code"]["const"] == code
    assert fields["data"]["type"] == "null"
    assert body["message"] in fields["message"]["examples"]
    assert not any("default" in field for field in fields.values())
    if "example" in media:
        assert media["example"] == body


def test_register_creates_user(client):
    resp = client.post(REGISTER, json={"username": "alice", "password": "pw-123456"})

    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 0
    assert body["data"]["username"] == "alice"
    assert body["data"]["id"] > 0  # 数据库真的分配了自增 id


def test_register_duplicate_username_rejected(client):
    client.post(REGISTER, json={"username": "bob", "password": "pw-123456"})
    # 同名再注册一次
    resp = client.post(REGISTER, json={"username": "bob", "password": "other"})

    _assert_documented_error(client, resp, 400, 40001)


def test_login_then_access_me(client):
    client.post(REGISTER, json={"username": "carol", "password": "pw-123456"})

    # 登录拿 token
    resp = client.post(LOGIN, json={"username": "carol", "password": "pw-123456"})
    assert resp.status_code == 200
    token = resp.json()["data"]["access_token"]
    assert token

    # 带 token 访问受保护接口
    resp = client.get(ME, headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    assert resp.json()["data"]["username"] == "carol"


def test_login_wrong_password_returns_401(client):
    client.post(REGISTER, json={"username": "dave", "password": "right-pw"})

    resp = client.post(LOGIN, json={"username": "dave", "password": "WRONG-pw"})

    assert resp.status_code == 401  # LoginFailedException
    assert resp.json()["code"] == 40101


def test_login_locks_at_failure_limit(client):
    credentials = {"username": "locked", "password": "right-password"}
    assert client.post(REGISTER, json=credentials).status_code == 200
    wrong = {**credentials, "password": "wrong-password"}
    for _ in range(MAX_LOGIN_FAILURES - 1):
        assert client.post(LOGIN, json=wrong).status_code == 401

    # 达到阈值后，即使下一次密码正确也应拒绝登录。
    for payload in (wrong, credentials):
        resp = client.post(LOGIN, json=payload)
        _assert_documented_error(client, resp, 429, 42901)


def test_openapi_scopes_auth_errors_to_their_operations(client):
    paths = client.get("/openapi.json").json()["paths"]
    for path, method, expected in (
        (REGISTER, "post", {"400"}),
        (LOGIN, "post", {"429"}),
        (ME, "get", set()),
        (LOGOUT, "post", set()),
    ):
        responses = paths[path][method]["responses"]
        assert responses.keys() & {"400", "429"} == expected


def test_me_without_token_rejected(client):
    resp = client.get(ME)
    assert resp.status_code == 401
