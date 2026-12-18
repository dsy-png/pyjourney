class BukuPO:
    def __init__(self, id_buku, judul, genre, harga_buku, durasi_po):
        self.id_buku = id_buku
        self.judul = judul
        self.genre = genre
        self.harga_buku = harga_buku
        self.durasi_po = durasi_po

    @staticmethod
    def semua(db):
        cursor = db.cursor()
        cursor.execute(
            "SELECT id_buku, judul, genre, harga_buku, durasi_po FROM bukupo"
        )
        hasil = [BukuPO(*baris) for baris in cursor.fetchall()]
        cursor.close()
        return hasil
