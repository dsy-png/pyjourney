class Pembeli:
    def __init__(self, nama, id_pembeli=None):
        self.id_pembeli = id_pembeli
        self.nama = nama

    def simpan(self, db):
        cursor = db.cursor()
        cursor.execute("INSERT INTO pembeli (nama) VALUES (%s)", (self.nama,))
        self.id_pembeli = cursor.lastrowid
        cursor.close()
