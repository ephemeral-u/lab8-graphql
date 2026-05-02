from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import asyncpg
from graphene import ObjectType, String, Int, List, Schema

app = FastAPI(title="Album Service", port=8002)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATABASE_URL = "postgresql://postgres:xoxogossipgirl@localhost/music"


class AlbumType(ObjectType):
    id = Int()
    name = String()
    artist = String()
    genre = String()
    year = Int()
    description = String()


class Query(ObjectType):
    get_albums = List(AlbumType)

    async def resolve_get_albums(self, info):
        conn = await asyncpg.connect(DATABASE_URL)
        rows = await conn.fetch("SELECT id, name, artist, genre, year, description FROM albums")
        await conn.close()
        return [{"id": r[0], "name": r[1], "artist": r[2], "genre": r[3], "year": r[4], "description": r[5]} for r in
                rows]


schema = Schema(query=Query)


@app.post("/graphql")
async def graphql(body: dict):
    result = await schema.execute_async(body.get("query"))
    return {"data": result.data}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8002)