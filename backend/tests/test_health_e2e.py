"""
🧪 Teste E2E — Health check
===========================
Sobe o app FastAPI e bate no `/health`, que por sua vez fala com o Postgres
(SELECT 1) e o Redis (PING) reais. É o teste que prova a fundação viva
ponta a ponta.

Pré-requisito: infra de pé (`docker compose up -d postgres redis`).
"""

from httpx import AsyncClient


async def test_health_ok(client: AsyncClient) -> None:
    """Com Postgres e Redis no ar, /health responde 200 e ambos 'ok'."""
    response = await client.get("/health")

    assert response.status_code == 200, response.text
    body = response.json()
    assert body["status"] == "ok"
    assert body["database"] == "ok"
    assert body["redis"] == "ok"
