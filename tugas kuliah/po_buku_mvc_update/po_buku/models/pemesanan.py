from models.buku import BukuPO
from models.pembeli import Pembeli

STATUS_MENUNGGU = "Menunggu Konfirmasi"
STATUS_DIKONFIRMASI = "Dikonfirmasi"


class DetailPemesanan:
    def __init__(self, buku, jumlah, id_detail=None):
        self.id_detail = id_detail
        self.buku = buku
        self.jumlah = jumlah

    @property
    def subtotal(self):
        return self.buku.harga_buku * self.jumlah


class Pemesanan:
    def __init__(self, pembeli, ongkir_lokal, id_pesanan=None, status=STATUS_MENUNGGU):
        self.id_pesanan = id_pesanan
        self.pembeli = pembeli
        self.ongkir_lokal = ongkir_lokal
        self.status_pemesanan = status
        self.detail = []

    def tambah_item(self, buku, jumlah):
        self.detail.append(DetailPemesanan(buku, jumlah))

    @property
    def total_bayar(self):
        return sum(d.subtotal for d in self.detail) + self.ongkir_lokal

    def simpan(self, db):
        cursor = db.cursor()
        try:
            self.pembeli.simpan(db)
            cursor.execute(
                "INSERT INTO pemesanan "
                "(id_pembeli, ongkir_lokal, total_bayar, status_pemesanan) "
                "VALUES (%s, %s, %s, %s)",
                (self.pembeli.id_pembeli, self.ongkir_lokal,
                 self.total_bayar, self.status_pemesanan),
            )
            self.id_pesanan = cursor.lastrowid
            for d in self.detail:
                cursor.execute(
                    "INSERT INTO detailpemesanan "
                    "(id_pesanan, id_buku, jumlah, subtotal) "
                    "VALUES (%s, %s, %s, %s)",
                    (self.id_pesanan, d.buku.id_buku, d.jumlah, d.subtotal),
                )
                d.id_detail = cursor.lastrowid
            db.commit()
        except Exception:
            db.rollback()
            raise
        finally:
            cursor.close()

    def konfirmasi(self, db):
        cursor = db.cursor()
        try:
            cursor.execute(
                "UPDATE pemesanan SET status_pemesanan = %s WHERE id_pesanan = %s",
                (STATUS_DIKONFIRMASI, self.id_pesanan),
            )
            db.commit()
            self.status_pemesanan = STATUS_DIKONFIRMASI
        except Exception:
            db.rollback()
            raise
        finally:
            cursor.close()

    def hapus(self, db):
        # Urutan hapus mengikuti relasi: detail dulu, lalu pesanan, lalu pembeli
        # (pembeli dihapus hanya jika sudah tidak punya pesanan lain).
        cursor = db.cursor()
        try:
            cursor.execute(
                "DELETE FROM detailpemesanan WHERE id_pesanan = %s",
                (self.id_pesanan,),
            )
            cursor.execute(
                "DELETE FROM pemesanan WHERE id_pesanan = %s",
                (self.id_pesanan,),
            )
            cursor.execute(
                "DELETE FROM pembeli WHERE id_pembeli = %s AND NOT EXISTS "
                "(SELECT 1 FROM pemesanan WHERE id_pembeli = %s)",
                (self.pembeli.id_pembeli, self.pembeli.id_pembeli),
            )
            db.commit()
        except Exception:
            db.rollback()
            raise
        finally:
            cursor.close()

    @staticmethod
    def semua(db, nama=None, status=None):
        cursor = db.cursor()
        sql = (
            "SELECT p.id_pesanan, p.id_pembeli, b.nama, p.ongkir_lokal, "
            "p.status_pemesanan "
            "FROM pemesanan p JOIN pembeli b ON p.id_pembeli = b.id_pembeli"
        )
        kondisi = []
        parameter = []
        if nama is not None:
            kondisi.append("b.nama = %s")
            parameter.append(nama)
        if status is not None:
            kondisi.append("p.status_pemesanan = %s")
            parameter.append(status)
        if kondisi:
            sql += " WHERE " + " AND ".join(kondisi)
        sql += " ORDER BY p.id_pesanan"
        cursor.execute(sql, tuple(parameter))

        daftar = []
        for id_pesanan, id_pembeli, nama_pembeli, ongkir, status_db in cursor.fetchall():
            pesanan = Pemesanan(Pembeli(nama_pembeli, id_pembeli), ongkir, id_pesanan, status_db)
            daftar.append(pesanan)

        for pesanan in daftar:
            cursor.execute(
                "SELECT d.id_detail, k.id_buku, k.judul, k.genre, "
                "k.harga_buku, k.durasi_po, d.jumlah "
                "FROM detailpemesanan d JOIN bukupo k ON d.id_buku = k.id_buku "
                "WHERE d.id_pesanan = %s ORDER BY d.id_detail",
                (pesanan.id_pesanan,),
            )
            for id_detail, *kolom_buku, jumlah in cursor.fetchall():
                pesanan.detail.append(
                    DetailPemesanan(BukuPO(*kolom_buku), jumlah, id_detail)
                )
        cursor.close()
        return daftar
