from pydantic import BaseModel

from ravyn import Gateway, Ravyn, post


class UserCreate(BaseModel):
    username: str


@post("/users")
async def create_user(user: UserCreate) -> UserCreate:
    return user


@post("/users-data")
async def create_user_data(data: UserCreate) -> UserCreate:
    return data


app = Ravyn(routes=[Gateway(handler=create_user), Gateway(handler=create_user_data)])
