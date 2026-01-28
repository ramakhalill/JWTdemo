from fastapi import FastAPI, Header, HTTPException
from jose import jwt, JWTError
from datetime import datetime, timedelta
from fastapi.middleware.cors import CORSMiddleware
from fastapi import Body

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

SECRET_KEY = "lskh8336383683" 
ALGORITHM = "HS256"

user = {
    "rama@gmail.com": {
        "email": "rama@gmail.com",
        "name": "Rama Ayoub",
        "password":"1234"
    }
}

@app.post("/login")
def login(email: str, password: str):
    user_data = user.get(email)

    if not user_data or password != user_data["password"]:
        raise HTTPException(status_code=401, detail="Wrong login")

    access_token = jwt.encode(
        {
            "email": user_data["email"],
            "name": user_data["name"],
            "exp": datetime.utcnow() + timedelta(minutes=15)
        },
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    refresh_token = jwt.encode(
        {
            "email": user_data["email"],
            "exp": datetime.utcnow() + timedelta(days=1)
        },
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "email": user_data["email"],
        "name": user_data["name"]
    }

@app.post("/user")
def user_info(
    access_token: str = Body(...),
    refresh_token: str = Body(...)
):
    try:
        data = jwt.decode(access_token, SECRET_KEY, algorithms=[ALGORITHM])
        return {
            "email": data["email"],
            "name": data["name"]
        }

    except JWTError:
        try:
            refresh_data = jwt.decode(refresh_token, SECRET_KEY, algorithms=[ALGORITHM])

            new_access_token = jwt.encode(
                {
                    "email": refresh_data["email"],
                    "exp": datetime.utcnow() + timedelta(minutes=15)
                },
                SECRET_KEY,
                algorithm=ALGORITHM
            )

            return {
                "access_token": new_access_token,
                "email": refresh_data["email"]
            }

        except JWTError:
            raise HTTPException(status_code=401, detail="Invalid tokens")
