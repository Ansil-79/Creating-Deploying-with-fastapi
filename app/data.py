import sqlite3

connection = sqlite3.connect("app/todos.db",check_same_thread=False)

connection.execute("create table if not exists users (SN integer primary key, username text unique, password text)")
connection.execute("create table if not exists todos (id integer primary key, task text, status text, username text, foreign key (username) references users(username))")
connection.commit()

def count_todo():
    rows=connection.execute("select * from todos")
    data=rows.fetchall()
    return len(data)

def fetch_todo(username: str):
    rows = connection.execute("select id, task, status from todos where username = ?", (username,)).fetchall()
    rows_array=[]
    for row in rows:
        rows_array.append({"id":row[0], "task":row[1], "status":row[2]})
    return rows_array

def append_todo(task: str, username: str):
    connection.execute("insert into todos (task, status,username) values (?,?,?)", (task, "pending", username ))
    connection.commit()

def del_todo(id: int):
    connection.execute("delete from todos where id = ?", (id,))

    connection.commit()

def delAll():
    connection.execute("delete from todos")
    connection.commit()

def create_user(username:str, password:str):
    connection.execute("insert into users (username, password) values (?,?)",(username,password))
    connection.commit()

def check_user(username:str, password:str):
    response = connection.execute("select * from users where username = ?", (username,))
    user = response.fetchone()

    if not user:
        return -1
    elif user[1] != username and user[2] == password:
        return -1
    elif user[1] == username and user[2] == password:
        return 1
    elif user[1] == username and user[2] != password:
        return 0
    else:
        return 0
    