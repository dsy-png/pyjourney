-- Jalankan SEKALI pada database po_buku yang sudah ada (phpMyAdmin > pilih po_buku > tab SQL).
-- Menambahkan kolom status untuk fitur konfirmasi pesanan.
-- Pesanan lama otomatis berstatus 'Menunggu Konfirmasi'.

ALTER TABLE pemesanan
  ADD COLUMN status_pemesanan VARCHAR(20) NOT NULL DEFAULT 'Menunggu Konfirmasi' AFTER total_bayar;
