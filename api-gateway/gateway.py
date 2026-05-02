from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import httpx

app = FastAPI(title="GraphQL Gateway", port=8000)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

SERVICES = {
    "user": "http://localhost:8001/graphql",
    "album": "http://localhost:8002/graphql",
    "review": "http://localhost:8004/graphql",
}

def route_query(query_string):
    query_lower = query_string.lower()

    if "getalbums" in query_lower:
        print(f"Маршрутизация в ALBUM сервис: {query_lower[:50]}")
        return "album"

    if "createreview" in query_lower or "getreviewsbyalbum" in query_lower or "create_review" in query_lower or "get_reviews_by_album" in query_lower:
        print(f"Маршрутизация в REVIEW сервис: {query_lower[:50]}")
        return "review"

    return "user"

@app.options("/graphql")
async def options_graphql():
    return {"message": "OK"}

@app.post("/graphql")
async def graphql_gateway(request: dict):
    query = request.get("query", "")
    variables = request.get("variables", {})

    print(f"\n=== ЗАПРОС В GATEWAY ===")
    print(f"Query: {query[:200]}")

    service = route_query(query)
    print(f"-> Сервис назначения: {service}")

    async with httpx.AsyncClient() as client:
        response = await client.post(
            SERVICES[service],
            json={"query": query, "variables": variables}
        )
        print(f"<- Статус: {response.status_code}")

        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.text)

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)