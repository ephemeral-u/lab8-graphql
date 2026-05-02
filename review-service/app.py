from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import asyncpg
from graphene import ObjectType, String, Int, Boolean, List, Schema

app = FastAPI(title="Review Service", port=8004)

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


class ReviewType(ObjectType):
    id = Int()
    userLogin = String()
    rating = Int()
    text = String()
    date = String()


class Query(ObjectType):
    get_reviews_by_album = List(ReviewType, album_id=Int())

    async def resolve_get_reviews_by_album(self, info, album_id):
        conn = await get_db()
        rows = await conn.fetch(
            "SELECT id, user_login, rating, text, date FROM reviews WHERE album_id = $1 ORDER BY date DESC",
            album_id
        )
        await conn.close()
        return [{"id": r[0], "userLogin": r[1], "rating": r[2], "text": r[3], "date": str(r[4])} for r in rows]


class Mutation(ObjectType):
    create_review = Boolean(user_login=String(), album_id=Int(), rating=Int(), text=String())

    async def resolve_create_review(self, info, user_login, album_id, rating, text):
        conn = await get_db()
        try:
            await conn.execute(
                "INSERT INTO reviews (user_login, album_id, rating, text) VALUES ($1, $2, $3, $4)",
                user_login, album_id, rating, text
            )
            await conn.close()
            return True
        except Exception as e:
            print(f"Review insert error: {e}")
            await conn.close()
            return False


schema = Schema(query=Query, mutation=Mutation)


@app.post("/graphql")
async def graphql(body: dict):
    result = await schema.execute_async(body.get("query"))
    if result.errors:
        print(f"Errors: {result.errors}")
    return {"data": result.data}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8004)