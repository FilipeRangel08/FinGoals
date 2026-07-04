"""
🧪 Testes E2E — Autenticação + isolamento multi-tenant (Fase 2)
===============================================================
Exercita register → login → refresh → /me contra Postgres/Redis reais, e o
invariante central: cada usuário só enxerga o próprio household.
"""

from httpx import AsyncClient

PREFIX = "/api/v1"
PASSWORD = "Senha@1234"


async def _register(client: AsyncClient, name: str, email: str):
    return await client.post(
        f"{PREFIX}/auth/register",
        json={"name": name, "email": email, "password": PASSWORD},
    )


def _auth(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


async def test_register_creates_household_and_returns_tokens(client: AsyncClient) -> None:
    resp = await _register(client, "Ana", "ana@example.com")
    assert resp.status_code == 201, resp.text
    body = resp.json()
    assert body["user"]["email"] == "ana@example.com"
    access = body["tokens"]["access_token"]
    assert access and body["tokens"]["refresh_token"]

    me = await client.get(f"{PREFIX}/auth/me", headers=_auth(access))
    assert me.status_code == 200
    assert me.json()["email"] == "ana@example.com"

    household = await client.get(f"{PREFIX}/households/me", headers=_auth(access))
    assert household.status_code == 200
    assert household.json()["id"]


async def test_duplicate_email_returns_409(client: AsyncClient) -> None:
    await _register(client, "Ana", "dup@example.com")
    resp = await _register(client, "Outra", "dup@example.com")
    assert resp.status_code == 409


async def test_login_wrong_password_returns_401(client: AsyncClient) -> None:
    await _register(client, "Ana", "ana2@example.com")
    resp = await client.post(
        f"{PREFIX}/auth/login", json={"email": "ana2@example.com", "password": "errada"}
    )
    assert resp.status_code == 401


async def test_refresh_rotation_invalidates_old_token(client: AsyncClient) -> None:
    reg = await _register(client, "Ana", "ana3@example.com")
    refresh = reg.json()["tokens"]["refresh_token"]

    first = await client.post(f"{PREFIX}/auth/refresh", json={"refresh_token": refresh})
    assert first.status_code == 200

    # o refresh antigo é single-use: reutilizar deve falhar
    reuse = await client.post(f"{PREFIX}/auth/refresh", json={"refresh_token": refresh})
    assert reuse.status_code == 401


async def test_household_isolation_between_users(client: AsyncClient) -> None:
    reg_a = await _register(client, "Ana", "iso-a@example.com")
    reg_b = await _register(client, "Beto", "iso-b@example.com")
    token_a = reg_a.json()["tokens"]["access_token"]
    token_b = reg_b.json()["tokens"]["access_token"]

    hh_a = await client.get(f"{PREFIX}/households/me", headers=_auth(token_a))
    hh_b = await client.get(f"{PREFIX}/households/me", headers=_auth(token_b))
    assert hh_a.status_code == 200 and hh_b.status_code == 200
    # cada usuário vê o SEU household — nunca o do outro
    assert hh_a.json()["id"] != hh_b.json()["id"]


async def test_me_requires_authentication(client: AsyncClient) -> None:
    resp = await client.get(f"{PREFIX}/auth/me")
    assert resp.status_code in (401, 403)


async def test_invalid_token_is_rejected(client: AsyncClient) -> None:
    resp = await client.get(f"{PREFIX}/auth/me", headers=_auth("not.a.valid.jwt"))
    assert resp.status_code == 401
