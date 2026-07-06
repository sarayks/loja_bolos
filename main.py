from fastapi import FastAPI, Depends, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from database import engine, SessionLocal, Base
from models import Categoria, Bolo
from fastapi.staticfiles import StaticFiles

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")

# cria as tabelas
Base.metadata.create_all(bind=engine)


# =========================
# CONEXÃO COM O BANCO
# =========================
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# =========================
# PÁGINA INICIAL (LISTA)
# =========================
@app.get("/", response_class=HTMLResponse)
def home(request: Request, db: Session = Depends(get_db)):

    bolos = db.query(Bolo).all()

    return templates.TemplateResponse(
        request=request,
        name="lista.html",
        context={
            "bolos": bolos
        }
    )


# =========================
# FORMULÁRIO
# =========================
@app.get("/novo", response_class=HTMLResponse)
def novo_bolo(request: Request, db: Session = Depends(get_db)):

    categorias = db.query(Categoria).all()

    return templates.TemplateResponse(
        request=request,
        name="form.html",
        context={
            "categorias": categorias
        }
    )

@app.get("/editar/{bolo_id}", response_class=HTMLResponse)
def editar_bolo(bolo_id: int, request: Request, db: Session = Depends(get_db)):

    bolo = db.query(Bolo).filter(Bolo.id == bolo_id).first()
    categorias = db.query(Categoria).all()

    return templates.TemplateResponse(
        request=request,
        name="form.html",
        context={
            "bolo": bolo,
            "categorias": categorias
        }
    )

@app.post("/editar/{bolo_id}")
def salvar_edicao(
    bolo_id: int,
    nome: str = Form(...),
    sabor: str = Form(...),
    preco: float = Form(...),
    categoria_id: int = Form(...),
    db: Session = Depends(get_db)
):

    bolo = db.query(Bolo).filter(Bolo.id == bolo_id).first()

    bolo.nome = nome
    bolo.sabor = sabor
    bolo.preco = preco
    bolo.categoria_id = categoria_id

    db.commit()

    return RedirectResponse("/", status_code=303)

@app.post("/excluir/{bolo_id}")
def excluir_bolo(bolo_id: int, db: Session = Depends(get_db)):

    bolo = db.query(Bolo).filter(Bolo.id == bolo_id).first()

    if bolo:
        db.delete(bolo)
        db.commit()

    return RedirectResponse("/", status_code=303)


# =========================
# CATEGORIAS
# =========================
@app.post("/categorias/")
def criar_categoria(nome: str, db: Session = Depends(get_db)):

    categoria = Categoria(nome=nome)

    db.add(categoria)
    db.commit()
    db.refresh(categoria)

    return categoria


# =========================
# BOLOS
# =========================
@app.post("/bolos/")
def criar_bolo(
    nome: str = Form(...),
    sabor: str = Form(...),
    preco: float = Form(...),
    categoria_id: int = Form(...),
    db: Session = Depends(get_db)
):

    bolo = Bolo(
        nome=nome,
        sabor=sabor,
        preco=preco,
        categoria_id=categoria_id
    )

    db.add(bolo)
    db.commit()
    db.refresh(bolo)

    return RedirectResponse(url="/", status_code=303)


@app.get("/bolos/")
def listar_bolos(db: Session = Depends(get_db)):
    return db.query(Bolo).all()


@app.put("/bolos/{bolo_id}")
def atualizar_bolo(
    bolo_id: int,
    nome: str,
    sabor: str,
    preco: float,
    categoria_id: int,
    db: Session = Depends(get_db)
):

    bolo = db.query(Bolo).filter(Bolo.id == bolo_id).first()

    if not bolo:
        return {"erro": "Bolo não encontrado"}

    bolo.nome = nome
    bolo.sabor = sabor
    bolo.preco = preco
    bolo.categoria_id = categoria_id

    db.commit()
    db.refresh(bolo)

    return bolo


@app.delete("/bolos/{bolo_id}")
def deletar_bolo(bolo_id: int, db: Session = Depends(get_db)):

    bolo = db.query(Bolo).filter(Bolo.id == bolo_id).first()

    if not bolo:
        return {"erro": "Bolo não encontrado"}

    db.delete(bolo)
    db.commit()

    return {"mensagem": "Bolo deletado com sucesso"}