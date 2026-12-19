import sqlite3

connection = sqlite3.connect("app/todos.db",check_same_thread=False)

connection.execute("create table if not exists todos (id integer primary key, task text, status text)")

def count_todo():
    rows=connection.execute("select * from todos")
    data=rows.fetchall()
    return len(data)

def fetch_todo():
    rows = connection.execute("select id, task, status from todos").fetchall()
    rows_array=[]
    for row in rows:
        rows_array.append({"id":row[0], "task":row[1], "status":row[2]})
    return rows_array

def append_todo(todo: str):
    connection.execute("insert into todos (task, status) values (?,?)", (todo, "pending"))
    connection.commit()

def del_todo(id: int):
    connection.execute("delete from todos where id = ?", (id,))

    connection.commit()

def delAll():
    connection.execute("delete from todos")
    connection.commit()