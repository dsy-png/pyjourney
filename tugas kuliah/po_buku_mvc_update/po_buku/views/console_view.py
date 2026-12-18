class ConsoleView:

    def menu_utama(self):
        print("\n=== SISTEM PO BUKU ===")
        print("1. Pembeli")
        print("2. Admin")
        print("0. Keluar")
        return input("Pilih menu: ")

    def menu_pembeli(self, nama):
        print(f"\n=== MENU PEMBELI: {nama} ===")
        print("1. Lihat katalog buku")
        print("2. Buat pesanan baru")
        print("3. Lihat daftar pesanan saya")
        print("4. Konfirmasi pesanan")
        print("5. Hapus pesanan")
        print("0. Kembali")
        return input("Pilih menu: ")

    def menu_admin(self):
        print("\n=== MENU ADMIN ===")
        print("1. Lihat daftar pesanan")
        print("2. Hapus pesanan")
        print("0. Kembali")
        return input("Pilih menu: ")

    def input_teks(self, prompt):
        return input(prompt)

    def pesan(self, teks):
        print(teks)

    def tampil_katalog(self, katalog):
        print("\n=== KATALOG BUKU PO ===")
        for nomor, b in enumerate(katalog, start=1):
            print(f"{nomor}. {b.judul} ({b.genre}) - Rp{b.harga_buku:,}")

    def tampil_ringkasan(self, pesanan):
        print("\n=== RINGKASAN PESANAN ===")
        print(f"Nama Pembeli  : {pesanan.pembeli.nama}")
        for nomor, d in enumerate(pesanan.detail, start=1):
            print(f"{nomor}. {d.buku.judul} ({d.buku.genre})")
            print(f"   Jumlah      : {d.jumlah}")
            print(f"   Harga       : Rp{d.buku.harga_buku:,}")
            print(f"   Subtotal    : Rp{d.subtotal:,}")
            print(f"   Estimasi PO : {d.buku.durasi_po}")
        print(f"Ongkir        : Rp{pesanan.ongkir_lokal:,}")
        print(f"Total bayar   : Rp{pesanan.total_bayar:,}")
        print(f"Status        : {pesanan.status_pemesanan}")

    def tampil_daftar_pesanan(self, daftar, judul="DAFTAR PESANAN PO"):
        print(f"\n=== {judul} ===")
        if not daftar:
            print("Belum ada pesanan.")
            return
        for p in daftar:
            print(f"#{p.id_pesanan} {p.pembeli.nama} - {p.status_pemesanan} - Total Rp{p.total_bayar:,}")
            for d in p.detail:
                print(f"   - {d.buku.judul} x{d.jumlah}")
