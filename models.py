from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from database import Base


class Categoria(Base):
    __tablename__ = "categorias"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String, nullable=False)

    # 🔥 relacionamento
    bolos = relationship("Bolo", back_populates="categoria")


class Bolo(Base):
    __tablename__ = "bolos"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String, nullable=False)
    sabor = Column(String, nullable=False)
    preco = Column(Float, nullable=False)

    categoria_id = Column(Integer, ForeignKey("categorias.id"))

    # 🔥 relacionamento
    categoria = relationship("Categoria", back_populates="bolos")