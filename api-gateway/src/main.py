try:
    from fastapi import FastAPI, HTTPException, Request # type: ignore
except ImportError as e:
    raise ImportError("fastapi is required. Install with 'pip install fastapi[all] uvicorn' and ensure your environment is active") from e
import httpx # type: ignore
import os

app = FastAPI(title="Nexus API Gateway", version="1.0.0")
CORE_SERVICE_URL = os.getenv("CORE_SERVICE_URL", "http://localhost:8001")

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "api-gateway"}

@app.api_route("/api/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def gateway_proxy(path: str, request: Request):
    auth_header = request.headers.get("Authorization")
    if not auth_header:
        raise HTTPException(status_code=401, detail="Missing Authorization Header")

    async with httpx.AsyncClient() as client:
        url = f"{CORE_SERVICE_URL}/{path}"
        body = await request.body()
        try:
            response = await client.request(
                method=request.method,
                url=url,
                headers=dict(request.headers),
                content=body
            )
            return response.json()
        except httpx.RequestError:
            raise HTTPException(status_code=503, detail="Downstream Service Unavailable")