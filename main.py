# from fastapi import FastAPI, HTTPException
# import uvicorn
# from pydantic import BaseModel

# app = FastAPI()

# books = [
#     {
#         "id": 1,
#         "title": "Асинхрнность в Python",
#         "author": "Меттью"
#     },
#     {
#         "id": 2,
#         "title": "Backend разработка в Python",
#         "aurthor": "Артём"
#     }
# ]


# @app.get(
#     "/books",
#     tags=["Книги"],
#     summary="Получить все книги")
# def read_books():
#     return books


# @app.get(
#     "/books/{id}",
#     tags=["Книги"],
#     summary="Получить одну книгу")
# def read_book(id: int):
#     for book in books:
#         if book['id'] == id:
#             return book 
#     raise HTTPException(status_code=404, detail="Книга не найдена")


# class NewBook(BaseModel):
#     title: str
#     author: str


# @app.post("/books", tags=["Книги"])
# def create_book(new_book: NewBook):
#     books.append({
#         "id": len(books) + 1,
#         "title": new_book.title,
#         "author": new_book.author,
#     })
#     return {"success": True, "message": "Книга успешно добавлена!"}


# if __name__ == "__main__":
#     uvicorn.run("main:app", reload=True)


# from pydantic import BaseModel, Field, EmailStr, ConfigDict
# from fastapi import FastAPI

# app = FastAPI()

# data = {
#     "email": "kar@yandex.ru",
#     "bio": None,
#     "age": 12,
# }


# class UserSchema(BaseModel):
#     email: EmailStr
#     bio: str | None = Field(max_length=1000)
    
#     model_config = ConfigDict(extra='forbid')
    

# class UserAgeSchema(UserSchema):
#     age: int = Field(ge=0, le=130)
    

# users = []

# @app.post("/users")
# def add_user(user: UserSchema):
#     users.append(user)
#     return {"ok": True, "message": "Юзер добавлен"}


# @app.get("/users")
# def show_users():
#     return users
    
    
# print(repr(UserAgeSchema(**data)))




# from typing import Annotated
# from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
# from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
# from sqlalchemy import select
# from fastapi import FastAPI, Depends
# from pydantic import BaseModel


# app = FastAPI()


# engine = create_async_engine('sqlite+aiosqlite:///books.db')

# new_session = async_sessionmaker(engine, expire_on_commit=False)


# async def get_session():
#     async with new_session() as session:
#         yield session
        
# SessionDep = Annotated[AsyncSession, Depends(get_session)]
        
        
# class Base(DeclarativeBase):
#     pass


# class BookModel(Base):
#     __tablename__ = "books"
    
#     id: Mapped[int] = mapped_column(primary_key=True)
#     title: Mapped[str]
#     author: Mapped[str]
    

# @app.post("/setup_database")
# async def setup_database():
#     async with engine.begin() as conn:
#         await conn.run_sync(Base.metadata.drop_all)
#         await conn.run_sync(Base.metadata.create_all)
#     return {"ok": True}


# class BookAddSchema(BaseModel):
#     title: str
#     author: str
    
    
# class BookSchema(BookAddSchema):
#     id: int


# @app.post("/books")
# async def add_book(data: BookAddSchema, session: SessionDep):
#     new_book = BookModel(
#         title=data.title,
#         author=data.author,
#     )
#     session.add(new_book)
#     await session.commit()
#     return {"ok": True}
    
    
# @app.get("/books")
# async def get_books(session: SessionDep):
#     query = select(BookModel)
#     result = await session.execute(query)
#     return result.scalars().all()




# from fastapi import Depends, FastAPI, HTTPException, Response
# from authx import AuthX, AuthXConfig
# from pydantic import BaseModel
# from typing import Annotated
# from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
# from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
# from sqlalchemy import select

# app = FastAPI()

# engine = create_async_engine('sqlite+aiosqlite:///login.db')

# new_session = async_sessionmaker(engine, expire_on_commit=False)


# async def get_session():
#     async with new_session() as session:
#         yield session
        
# SessionDep = Annotated[AsyncSession, Depends(get_session)]
        
        
# class Base(DeclarativeBase):
#     pass


# class LoginModel(Base):
#     __tablename__ = "users"
    
#     id: Mapped[int] = mapped_column(primary_key=True)
#     username: Mapped[str]
#     password: Mapped[str]

# config = AuthXConfig()
# config.JWT_SECRET_KEY = "SECRET_KEY"
# config.JWT_ACCESS_COOKIE_NAME = "my_access_token"
# config.JWT_TOKEN_LOCATION = ["cookies"]

# security = AuthX(config=config)

# class UserLoginSchema(BaseModel):
#     username: str
#     password: str
    
    
# @app.post("/setup_database")
# async def setup_database():
#     async with engine.begin() as conn:
#         await conn.run_sync(Base.metadata.drop_all)
#         await conn.run_sync(Base.metadata.create_all)
#     return {"ok": True}


# @app.post("/add_user")
# async def add_user(data: UserLoginSchema, session: SessionDep):
#     new_user = LoginModel(
#         username=data.username,
#         password=data.password,
#     )
#     session.add(new_user)
#     await session.commit()
#     return {"ok": True}
    

# @app.post("/login")
# async def login(session: SessionDep, creds: UserLoginSchema, response: Response):
#     query = select(LoginModel).where(LoginModel.username == creds.username)
#     result = await session.execute(query)
#     user = result.scalar_one_or_none()
    
#     if user:
#         token = security.create_access_token(uid="12345")
#         response.set_cookie(config.JWT_ACCESS_COOKIE_NAME, token)
#         return {"access_token": token}
#     raise HTTPException(status_code=401, detail="Incorrect username or password")
    


# @app.get("/protected", dependencies=[Depends(security.access_token_required)])
# def protected():
#     return {"data": "TOP SECRET"}



# import asyncio
# import time
# from fastapi import FastAPI, BackgroundTasks

# app = FastAPI()


# def sync_task():
#     time.sleep(3)
#     print("Отправлен email")
    
    
# async def async_task():
#     await asyncio.sleep(3)
#     print("Сделан запрос в сторонний API")
    
    
# @app.post("/")
# async def some_route(bg: BackgroundTasks):
#     ...
#     # asyncio.create_task(async_task())
#     bg.add_task(async_task)
#     return {"ok": True}



# from fastapi import FastAPI, File, UploadFile
# from fastapi.responses import StreamingResponse, FileResponse


# app = FastAPI()

# @app.post("/files")
# async def upload_file(uploaded_file: UploadFile):
#     file = uploaded_file.file
#     filename = uploaded_file.filename
#     with open(f"1_{filename}", "wb") as f:
#         f.write(file.read())


# @app.post("/multiple_files")
# async def upload_files(uploaded_files: list[UploadFile]):
#     for uploaded_file in uploaded_files:
#         file = uploaded_file.file
#         filename = uploaded_file.filename
#         with open(f"1_{filename}", "wb") as f:
#             f.write(file.read())
            
            
# @app.get("/files/{filename}")
# async def get_file(filename: str):
#     return FileResponse(filename)


# def iterfile(filename: str):
#     with open(filename, 'rb') as file:
#         while chunk := file.read(1024 * 1024):    
#             yield chunk

# @app.get("/files/streaming/{filename}")
# async def get_streaming_file(filename: str):
#     return StreamingResponse(iterfile(filename), media_type="video/mp4")



from fastapi import FastAPI
import uvicorn


app = FastAPI()


@app.get("/users", tags=["Пользователи"], summary="Получить пользователей")
async def get_users():
    return [{"id": 1, "name": "Artem"}]


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000)