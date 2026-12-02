from fastapi import FastAPI, HTTPException, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel, JsonValue


class Entry(BaseModel):
    value: JsonValue


def create_app() -> FastAPI:
    app = FastAPI(title="Key-Value Store")
    entries: dict[str, Entry] = {}

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.put("/kv/{key}", response_model=Entry)
    async def put(key: str, entry: Entry) -> JSONResponse:
        try:
            response = JSONResponse(entry.model_dump())
        except ValueError:
            raise HTTPException(422, "Value must be valid JSON") from None
        entries[key] = entry
        return response

    @app.get("/kv/{key}")
    async def get(key: str) -> Entry:
        try:
            return entries[key]
        except KeyError:
            raise HTTPException(404, "Key not found") from None

    @app.delete("/kv/{key}", status_code=204)
    async def delete(key: str) -> Response:
        entries.pop(key, None)
        return Response(status_code=204)

    return app
