from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.responses import HTMLResponse, FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from data import (
    append_todo,
    fetch_todo,
    del_todo,
    count_todo,
    delAll,
    create_user,
    create_session,
    check_session,
    username_existence_check,
    get_stored_hash,
    terminate_session,
)
from fastapi import Request, Response, HTTPException
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

#
#
#
#

ph = PasswordHasher()
app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")

#
#
#
#


class todo(BaseModel):
    task: str


class deltodo(BaseModel):
    id: str


class credentials(BaseModel):
    username: str
    password: str


#
#
#
#


# Important Functions
# Session authenticating: whether session from cookie exists on the database
def authenticateSession(request: Request):
    idfromcookie = request.cookies.get("sessionId")
    username = check_session(idfromcookie)

    if username is None:
        raise HTTPException(status_code=401)
        # username wont be returned if 'if' condition above is true (breaks out of the function)
    return username


#
#
#
#


# Endpoints handling login and signups
@app.get("/", response_class=FileResponse)
def loginpage():
    return "app/login.html"


# If, just in case, direct get request on /login endpoint
@app.get("/login")
def get_login():
    return FileResponse("app/login.html")


@app.post("/login")
def login(cred: credentials, response: Response):
    storedhash = get_stored_hash(cred.username)
    if storedhash is None:
        return -1

    try:
        ph.verify(storedhash, cred.password)
    except VerifyMismatchError:
        return 0

    sessionId = create_session(cred.username)
    response.set_cookie("sessionId", sessionId, httponly=True, secure=True)

    return 1


@app.post("/signup")
def signup(cred: credentials):

    if username_existence_check(cred.username):
        raise HTTPException(status_code=409, detail="Username already exists")

    create_user(cred.username, ph.hash(cred.password))


# Todo list is displayed at "todos" endpoint. The data from that endpoint is fetched into "/home" endpoint, and displayed beautifully. This is a way to display two different types of responses in single endpoint (todolist which is json format and the heading which is html response)


@app.get("/home")
def dashboard(request: Request):
    sessionId = request.cookies.get("sessionId")
    username = check_session(sessionId)

    if username is None:
        return RedirectResponse("/login")

    return FileResponse("app/index.html", headers={"Cache-Control": "no-store"})


@app.get("/currentuser")
async def user(request: Request):
    username = authenticateSession(request)
    return username


@app.get("/todos")
def get_todos(request: Request):
    # authenticateSession returns username after validating session in cookie against session in database
    username = authenticateSession(request)
    return fetch_todo(username)


# Endpoint to handle post request on '/todos' endpoint: appends a new todo in the database, and updates the browser
@app.post("/todos")
def add_todo(todo: todo, request: Request):
    username = authenticateSession(request)
    append_todo(todo.task, username)


#
#
#
#


# Endpoint to handle delete request on '/todos' endpoint: deletes the stated todo from the database and updates the browswer
@app.delete("/todos")
def delete_todo(info: deltodo, request: Request):
    username = authenticateSession(request)
    del_todo(int(info.id), username)


# Endpoint that handles delete all request
@app.delete("/deleteAll")
def deleteAll(request: Request):
    username = authenticateSession(request)
    delAll(username)


#
#
#
#


# Endpoint that handles logout
@app.post("/logout")
def logout(request: Request, response: Response):
    sessionId = request.cookies.get("sessionId")
    if sessionId:
        response.delete_cookie("sessionId")
    terminate_session(sessionId)
