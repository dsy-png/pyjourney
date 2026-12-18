from models.buku import BukuPO
from models.pembeli import Pembeli
from models.pemesanan import Pemesanan, STATUS_MENUNGGU


class POController:
    def __init__(self, db, view, ongkir=35000):
        self.db = db
        self.view = view
        self.ongkir = ongkir

    def jalankan(self):
        while True:
            pilihan = self.view.menu_utama().strip()
            if pilihan == "1":
                self.proses_pembeli()
            elif pilihan == "2":
                self.proses_admin()
            elif pilihan == "0":
                self.view.pesan("Terima kasih!")
                break
            else:
                self.view.pesan("Menu tidak valid.")

    # ---------- Pembeli ----------

    def proses_pembeli(self):
        katalog = BukuPO.semua(self.db)
        if not katalog:
            self.view.pesan("Katalog masih kosong.")
            return

        nama = ""
        while not nama:
            nama = self.view.input_teks("Masukkan Nama Pembeli: ").strip()

        while True:
            pilihan = self.view.menu_pembeli(nama).strip()
            if pilihan == "1":
                self.view.tampil_katalog(katalog)
            elif pilihan == "2":
                self._buat_pesanan(nama, katalog)
            elif pilihan == "3":
                self._lihat_pesanan_saya(nama)
            elif pilihan == "4":
                self._konfirmasi_pesanan(nama)
            elif pilihan == "5":
                self._hapus_pesanan_pembeli(nama)
            elif pilihan == "0":
                break
            else:
                self.view.pesan("Menu tidak valid.")

    def _buat_pesanan(self, nama, katalog):
        pesanan = Pemesanan(Pembeli(nama), self.ongkir)
        self.view.tampil_katalog(katalog)

        while True:
            buku = self._pilih_buku(katalog)
            jumlah = self._baca_angka("Jumlah: ", 1)
            pesanan.tambah_item(buku, jumlah)
            lagi = self.view.input_teks("Tambah buku PO lain? (y/n): ")
            if lagi.strip().lower() != "y":
                break

        self.view.tampil_ringkasan(pesanan)
        try:
            pesanan.simpan(self.db)
            self.view.pesan(f"Pesanan #{pesanan.id_pesanan} berhasil disimpan.")
        except Exception as e:
            self.view.pesan(f"Gagal menyimpan pesanan: {e}")

    def _lihat_pesanan_saya(self, nama):
        daftar = Pemesanan.semua(self.db, nama=nama)
        self.view.tampil_daftar_pesanan(daftar, f"DAFTAR PESANAN {nama.upper()}")

    def _konfirmasi_pesanan(self, nama):
        menunggu = Pemesanan.semua(self.db, nama=nama, status=STATUS_MENUNGGU)
        if not menunggu:
            self.view.pesan("Tidak ada pesanan yang perlu dikonfirmasi.")
            return
        self.view.tampil_daftar_pesanan(menunggu, "PESANAN MENUNGGU KONFIRMASI")
        pesanan = self._pilih_pesanan(menunggu)
        if pesanan is None:
            return
        self.view.tampil_ringkasan(pesanan)
        if self._yakin("Konfirmasi pesanan ini? (y/n): "):
            try:
                pesanan.konfirmasi(self.db)
                self.view.pesan(f"Pesanan #{pesanan.id_pesanan} berhasil dikonfirmasi.")
            except Exception as e:
                self.view.pesan(f"Gagal mengonfirmasi pesanan: {e}")
        else:
            self.view.pesan("Konfirmasi dibatalkan.")

    def _hapus_pesanan_pembeli(self, nama):
        # Pembeli hanya boleh menghapus pesanan yang belum dikonfirmasi.
        menunggu = Pemesanan.semua(self.db, nama=nama, status=STATUS_MENUNGGU)
        self._hapus_pesanan(menunggu, "PESANAN YANG BISA DIHAPUS")

    # ---------- Admin ----------

    def proses_admin(self):
        while True:
            pilihan = self.view.menu_admin().strip()
            if pilihan == "1":
                self.view.tampil_daftar_pesanan(Pemesanan.semua(self.db))
            elif pilihan == "2":
                # Admin boleh menghapus pesanan apa pun.
                self._hapus_pesanan(Pemesanan.semua(self.db), "HAPUS PESANAN")
            elif pilihan == "0":
                break
            else:
                self.view.pesan("Menu tidak valid.")

    # ---------- Bantuan ----------

    def _hapus_pesanan(self, daftar, judul):
        if not daftar:
            self.view.pesan("Tidak ada pesanan yang bisa dihapus.")
            return
        self.view.tampil_daftar_pesanan(daftar, judul)
        pesanan = self._pilih_pesanan(daftar)
        if pesanan is None:
            return
        if self._yakin(f"Hapus pesanan #{pesanan.id_pesanan}? (y/n): "):
            try:
                pesanan.hapus(self.db)
                self.view.pesan(f"Pesanan #{pesanan.id_pesanan} berhasil dihapus.")
            except Exception as e:
                self.view.pesan(f"Gagal menghapus pesanan: {e}")
        else:
            self.view.pesan("Penghapusan dibatalkan.")

    def _pilih_pesanan(self, daftar):
        nomor = self._baca_angka("Masukkan nomor pesanan (0 untuk batal): ", 0)
        if nomor == 0:
            return None
        for pesanan in daftar:
            if pesanan.id_pesanan == nomor:
                return pesanan
        self.view.pesan("Nomor pesanan tidak ditemukan.")
        return None

    def _yakin(self, prompt):
        return self.view.input_teks(prompt).strip().lower() == "y"

    def _pilih_buku(self, katalog):
        nomor = self._baca_angka("Pilih nomor buku: ", 1, len(katalog))
        return katalog[nomor - 1]

    def _baca_angka(self, prompt, minimal, maksimal=None):
        while True:
            teks = self.view.input_teks(prompt).strip()
            if teks.isdigit():
                angka = int(teks)
                if angka >= minimal and (maksimal is None or angka <= maksimal):
                    return angka
            rentang = f"{minimal}-{maksimal}" if maksimal else f">= {minimal}"
            self.view.pesan(f"Input tidak valid, masukkan angka {rentang}.")
