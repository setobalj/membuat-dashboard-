import os
import uuid
from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from database import get_db
from models import Post, User

router = APIRouter()
templates = Jinja2Templates(directory="templates")

# Folder tempat menyimpan gambar postingan yang diupload
UPLOAD_DIR = "static/uploads"


# ── HALAMAN DASHBOARD (Read) ─────────────────────────────────
# Fungsi ini menampilkan halaman dashboard beserta semua catatan user.
@router.get("/dashboard/{user_id}", response_class=HTMLResponse)
def dashboard_page(user_id: int, request: Request, db: Session = Depends(get_db)):
    # Cari user berdasarkan ID yang dipilih
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User tidak ditemukan")

    # Ambil semua postingan milik user tersebut, urut dari yang terbaru
    posts = db.query(Post).filter(Post.user_id == user_id).order_by(Post.created_at.desc()).all()

    return templates.TemplateResponse(request, "dashboard.html", {
        "user": user,
        "posts": posts,
        "created": request.query_params.get("created"),
        "error": None,
    })


# ── BUAT POSTINGAN BARU (Create) ─────────────────────────────
# Fungsi ini menerima tulisan dan/atau gambar dari form dashboard.
@router.post("/dashboard/{user_id}")
async def create_post(
    user_id: int,
    request: Request,
    content: str = Form(""),
    photo: UploadFile | None = File(None),
    db: Session = Depends(get_db),
):
    # Cari user yang sedang login/aktif
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User tidak ditemukan")

    # Siapkan variabel untuk nama file gambar
    image_filename = None

    # Validasi: setidaknya ada isi tulisan atau ada gambar yang diupload
    has_text = bool(content and content.strip())
    if photo and photo.filename:
        allowed_types = ["image/jpeg", "image/png", "image/gif", "image/webp"]
        if photo.content_type not in allowed_types:
            posts = db.query(Post).filter(Post.user_id == user_id).order_by(Post.created_at.desc()).all()
            return templates.TemplateResponse(request, "dashboard.html", {
                "user": user,
                "posts": posts,
                "error": "File harus berupa gambar (JPG, PNG, GIF, WEBP)",
            })

        # Buat nama file unik agar tidak tertimpa dengan file lain
        file_extension = photo.filename.split(".")[-1]
        image_filename = f"{uuid.uuid4()}.{file_extension}"
        file_path = os.path.join(UPLOAD_DIR, image_filename)

        # Simpan file gambar ke folder static/uploads
        contents = await photo.read()
        with open(file_path, "wb") as f:
            f.write(contents)

    if not has_text and not image_filename:
        posts = db.query(Post).filter(Post.user_id == user_id).order_by(Post.created_at.desc()).all()
        return templates.TemplateResponse(request, "dashboard.html", {
            "user": user,
            "posts": posts,
            "error": "Silakan isi tulisan atau pilih gambar terlebih dahulu",
        })

    # Buat objek Post baru lalu simpan ke database
    new_post = Post(
        user_id=user_id,
        content=content.strip() if has_text else None,
        image_path=image_filename,
    )
    db.add(new_post)
    db.commit()

    # Setelah berhasil, redirect kembali ke halaman dashboard dengan pesan sukses
    return RedirectResponse(url=f"/dashboard/{user_id}?created=1", status_code=303)


# ── HAPUS POSTINGAN (Delete) ────────────────────────────────
# Fungsi ini menghapus satu postingan berdasarkan ID-nya.
@router.post("/dashboard/{user_id}/delete-post/{post_id}")
def delete_post(user_id: int, post_id: int, db: Session = Depends(get_db)):
    # Cari postingan yang ingin dihapus
    post = db.query(Post).filter(Post.id == post_id, Post.user_id == user_id).first()

    if not post:
        raise HTTPException(status_code=404, detail="Postingan tidak ditemukan")

    # Hapus file gambar dari folder jika ada
    if post.image_path:
        image_path = os.path.join(UPLOAD_DIR, post.image_path)
        if os.path.exists(image_path):
            os.remove(image_path)

    # Hapus data postingan dari database
    db.delete(post)
    db.commit()

    return RedirectResponse(url=f"/dashboard/{user_id}?deleted=1", status_code=303)


# ── LOGOUT DARI DASHBOARD ────────────────────────────────────
# Fungsi ini mengarahkan user kembali ke halaman login.
@router.get("/dashboard/{user_id}/logout")
def dashboard_logout(user_id: int):
    return RedirectResponse(url="/login", status_code=303)
