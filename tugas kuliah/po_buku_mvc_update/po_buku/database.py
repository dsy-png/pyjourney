import mysql.connector

CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "po_buku",
}


def koneksi():
    return mysql.connector.connect(**CONFIG)
