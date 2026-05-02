from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import asyncpg
import bcrypt
from graphene import ObjectType, String, Boolean, List, Int, Schema

app = FastAPI(title="User Service", port=8001)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATABASE_URL = "postgresql://postgres:xoxogossipgirl@localhost/music"


async def get_db():
    return await asyncpg.connect(DATABASE_URL)


class Query(ObjectType):
    getFavouriteAlbums = List(Int, userLogin=String())

    async def resolve_getFavouriteAlbums(self, info, userLogin):
        conn = await get_db()
        rows = await conn.fetch(
            "SELECT album_id FROM user_favourite_albums WHERE user_login = $1",
            userLogin
        )
        await conn.close()
        return [row['album_id'] for row in rows]


class Mutation(ObjectType):
    register = Boolean(login=String(), password=String(), email=String())
    login = Boolean(login=String(), password=String())
    addToFavourites = Boolean(userLogin=String(), albumId=Int())
    removeFromFavourites = Boolean(userLogin=String(), albumId=Int())

    async def resolve_register(self, info, login, password, email):
        conn = await get_db()
        hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
        try:
            await conn.execute(
                "INSERT INTO users (login, password, email) VALUES ($1, $2, $3)",
                login, hashed.decode(), email
            )
            await conn.close()
            return True
        except Exception as e:
            print(f"Registration error: {e}")
            await conn.close()
            return False

    async def resolve_login(self, info, login, password):
        conn = await get_db()
        user = await conn.fetchrow(
            "SELECT password FROM users WHERE login = $1", login
        )
        await conn.close()
        if user and bcrypt.checkpw(password.encode(), user['password'].encode()):
            return True
        return False

    async def resolve_addToFavourites(self, info, userLogin, albumId):
        conn = await get_db()
        try:
            await conn.execute(
                "INSERT INTO user_favourite_albums (user_login, album_id) VALUES ($1, $2)",
                userLogin, albumId
            )
            await conn.close()
            return True
        except Exception as e:
            print(f"addToFavourites error: {e}")
            await conn.close()
            return False

    async def resolve_removeFromFavourites(self, info, userLogin, albumId):
        conn = await get_db()
        await conn.execute(
            "DELETE FROM user_favourite_albums WHERE user_login = $1 AND album_id = $2",
            userLogin, albumId
        )
        await conn.close()
        return True


schema = Schema(query=Query, mutation=Mutation)


@app.post("/graphql")
async def graphql(body: dict):
    result = await schema.execute_async(body.get("query"))
    if result.errors:
        print(f"Errors: {result.errors}")
    return {"data": result.data}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8001)