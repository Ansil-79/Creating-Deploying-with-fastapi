import sqlite3
import secrets
from datetime import datetime, timedelta, timezone

SESSION_TTL_SECONDS = 60

connection = sqlite3.connect("app/todos.db", check_same_thread=False)

connection.execute(
    "create table if not exists users (SN integer primary key, username text unique, password text)"
)
connection.execute(
    "create table if not exists sessions (sessionId text primary key, username text, expiresAt integer, foreign key (username) references users(username))"
)
connection.execute(
    "create table if not exists todos (id integer primary key, task text, status text, username text, foreign key (username) references users(username))"
)
connection.commit()


# TABLE SESSIONS
def create_session(username: str):
    sessionId = secrets.token_urlsafe(32)
    expiresAt = datetime.now(timezone.utc) + timedelta(seconds=SESSION_TTL_SECONDS)
    connection.execute(
        "insert into sessions (sessionId, username, expiresAt) values (?, ? ,?)",
        (sessionId, username, expiresAt.isoformat()),
    )
    connection.commit()
    return sessionId


def check_session(sessionId: str):
    response = connection.execute(
        "select * from sessions where sessionid = ?", (sessionId,)
    )
    user = response.fetchone()
    if user is None:
        return None
    else:
        name = user[1]
        expiresAtstr = user[2]
        expiresAt = datetime.fromisoformat(expiresAtstr)

        if expiresAt < datetime.now(timezone.utc):
            return None
        else:
            return name


# TABLE USERS
def create_user(username: str, password: str):
    connection.execute(
        "insert into users (username, password) values (?,?)", (username, password)
    )
    connection.commit()


def check_user(username: str, password: str):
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


def username_existence_check(username: str):
    result = connection.execute(
        "SELECT 1 FROM users WHERE username = ?", (username,)
    ).fetchone()

    if result:
        return True
    return False


# TABLE TODOS
def count_todo():
    rows = connection.execute("select * from todos")
    data = rows.fetchall()
    return len(data)


def fetch_todo(username: str):
    rows = connection.execute(
        "select id, task, status from todos where username = ?", (username,)
    ).fetchall()
    rows_array = []
    for row in rows:
        rows_array.append({"id": row[0], "task": row[1], "status": row[2]})
    return rows_array


def append_todo(task: str, username: str):
    connection.execute(
        "insert into todos (task, status,username) values (?,?,?)",
        (task, "pending", username),
    )
    connection.commit()


def del_todo(id: int, username: str):
    connection.execute(
        "delete from todos where id = ? and username = ?", (id, username)
    )

    connection.commit()


def delAll(username: str):
    connection.execute("delete from todos where username = ?", (username,))
    connection.commit()
