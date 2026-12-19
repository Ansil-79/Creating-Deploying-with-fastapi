from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.responses import FileResponse
from pydantic import BaseModel
from data import append_todo, fetch_todo, del_todo, count_todo, delAll
from fastapi.staticfiles import StaticFiles


app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")

class todo(BaseModel):
    task : str

class deltodo (BaseModel):
    id : str

@app.get("/todos")
def get_todos():
    return fetch_todo()


# Todo list is displayed at "todos" endpoint. The data from that endpoint is fetched into "/home" endpoint, and displayed beautifully. This is a way to display two different types of responses in single endpoint (todolist which is json format and the heading which is html response)
@app.get("/", response_class=HTMLResponse)
def home():
    return FileResponse("app/index.html")

#Function handle post request on '/todos' endpoint: appends a new todo in the database, and updates the browser
@app.post("/todos")
def add_todo(todo: todo):
    append_todo(todo.task)

#Function to handle delete request on '/todos' endpoint: deletes the stated todo from the database and updates the browswer
@app.delete("/todos")
def delete_todo(id: deltodo ):
    del_todo(int(id.id))


#Endpoint that handles delete all request
@app.delete("/deleteAll")
def deleteAll():
    delAll()