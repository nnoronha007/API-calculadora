from fastapi import FastAPI, HTTPException, Depends

from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy import Column, Integer, String, create_engine

from sqlalchemy.orm import sessionmaker, Session, declarative_base

import uvicorn

import os
 
# CONFIGURAÇÃO DE BANCO DE DADOS

base_dir = os.path.abspath(os.path.dirname(__file__))

db_path = os.path.join(base_dir, 'usuarios.db')

DATABASE_URL = f"sqlite:///{db_path}"
 
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()
 
class UsuarioDB(Base):

    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True)

    login = Column(String, unique=True, nullable=False)

    senha = Column(String, nullable=False)
 
Base.metadata.create_all(bind=engine)
 
# INICIALIZAÇÃO DA API

app = FastAPI()
 
# --- CONFIGURAÇÃO DE REDE (CORS) ---

app.add_middleware(

    CORSMiddleware,

    allow_origins=["*"], 

    allow_methods=["*"],

    allow_headers=["*"],

)
 
def get_db():

    db = SessionLocal()

    try:

        yield db

    finally:

        db.close()
 
# CRIA USUÁRIO PADRÃO SE NÃO EXISTIR

@app.on_event("startup")

def startup():

    db = SessionLocal()

    if not db.query(UsuarioDB).filter(UsuarioDB.login == "admin").first():

        db.add(UsuarioDB(login="admin", senha="admin"))

        db.commit()

    db.close()
 
# --- ROTA DE LOGIN CORRIGIDA PARA O C# ---

@app.post("/login")
async def login(dados: dict, db: Session = Depends(get_db)):
    print(f"Recebi do C#: {dados}") 
    # BUSCA EXATAMENTE AS CHAVES QUE APARECERAM NO SEU LOG
    login_enviado = dados.get("usuario") # Tudo minúsculo aqui
    senha_enviada = dados.get("senha")   # Tudo minúsculo aqui
 
    usuario_encontrado = db.query(UsuarioDB).filter(
        UsuarioDB.login == login_enviado,
        UsuarioDB.senha == senha_enviada
    ).first()
 
    if usuario_encontrado:
        # Retorna o que o seu UsuarioDTO espera
        return {
            "Id": usuario_encontrado.id, 
            "Login": usuario_encontrado.login, 
            "Perfil": "Admin"
        }
    # Se cair aqui, o Python avisa o C# que não achou no banco
    raise HTTPException(status_code=401, detail="Incorreto")
 
if __name__ == '__main__':

    uvicorn.run(app, host="0.0.0.0", port=8000)
 