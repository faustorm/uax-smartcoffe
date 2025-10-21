import sqlite3

def init_db():
    conn = sqlite3.connect("smartcoffee.db")
    data = conn.execute("select * from clientes")
    print(data.fetchall())
    conn.close()
