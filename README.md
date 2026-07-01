# latihan_pythondasar

## Fitur Utama
- Sistem autentikasi dengan fitur register, login, dan logout.
- Halaman profil user untuk melihat, mengubah data, mengunggah foto, dan menghapus akun.
- Halaman dashboard setelah login yang menampilkan beranda pengguna.
- Fitur posting catatan/utas dengan dukungan teks dan upload gambar.
- Riwayat catatan di dashboard dengan opsi untuk menghapus postingan.

## Perubahan dan Penambahan
- `app.py`
  - Menambahkan router `dashboard` agar endpoint dashboard terdaftar di aplikasi.
  - Mengubah redirect login agar menuju ke halaman dashboard.
- `routers/auth.py`
  - Mengubah alur login agar user diarahkan ke `/dashboard/{user_id}` setelah berhasil login.
- `routers/profile.py`
  - Menyediakan halaman profil untuk melihat dan mengedit data user, upload foto, serta hapus akun.
- `routers/dashboard.py`
  - Menambahkan route dashboard untuk menampilkan halaman beranda setelah login.
  - Menambahkan endpoint untuk membuat postingan baru (teks + gambar).
  - Menambahkan endpoint untuk menghapus postingan.
- `models.py`
  - Menambahkan model `Post` untuk menyimpan catatan/utas pengguna.
  - Menambahkan relasi antara `User` dan `Post`.
- `templates/dashboard.html`
  - Menambahkan form input catatan dan upload gambar.
  - Menambahkan daftar riwayat postingan dengan tombol hapus.

## Struktur Folder Penting
- `templates/` untuk semua file HTML.
- `routers/` untuk logika endpoint FastAPI.
- `static/uploads/` untuk menyimpan file gambar upload.

## Cara Menjalankan
1. Install dependency: `pip install -r requirements.txt`
2. Jalankan server: `python app.py`
3. Buka browser ke: `http://localhost:8000`

