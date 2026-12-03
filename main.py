from fastapi import FastAPI, HTTPException
from sqlmodel import Field, Session, SQLModel, create_engine, select

engine = create_engine("sqlite:///westeros.db")


class PersonagemEntrada(SQLModel):
    nome: str = Field(min_length=1)
    casa: str = Field(min_length=1)
    titulo: str | None = None
    idade: int | None = Field(default=None, ge=0)
    vivo: bool = True


class Personagem(PersonagemEntrada, table=True):
    id: int | None = Field(default=None, primary_key=True)


SQLModel.metadata.create_all(engine)

app = FastAPI(title="A Cidadela de Westeros")


@app.post("/personagens", response_model=Personagem, status_code=201)
def novo(dados: PersonagemEntrada):
    pers = Personagem.model_validate(dados)
    with Session(engine) as db:
        db.add(pers)
        db.commit()
        db.refresh(pers)
        return pers


@app.get("/personagens", response_model=list[Personagem])
def listar_todos(offset: int = 0, limit: int = 10):
    with Session(engine) as sessao:
        resultado = sessao.exec(select(Personagem).offset(offset).limit(limit))
        return resultado.all()


@app.get("/personagens/{personagem_id}", response_model=Personagem)
def pega_um(personagem_id: int):
    with Session(engine) as s:
        achou = s.get(Personagem, personagem_id)
        if not achou:
            raise HTTPException(status_code=404, detail="Personagem não encontrado")
        return achou


@app.put("/personagens/{personagem_id}", response_model=Personagem)
def atualiza(personagem_id: int, dados: PersonagemEntrada):
    with Session(engine) as banco:
        velho = banco.get(Personagem, personagem_id)
        if not velho:
            raise HTTPException(status_code=404, detail="Personagem não encontrado")
        velho.sqlmodel_update(dados.model_dump())
        banco.add(velho)
        banco.commit()
        banco.refresh(velho)
        return velho


@app.delete("/personagens/{personagem_id}", status_code=204)
def deletar_personagem(personagem_id: int):
    with Session(engine) as sessao_db:
        p = sessao_db.get(Personagem, personagem_id)
        if not p:
            raise HTTPException(status_code=404, detail="Personagem não encontrado")
        sessao_db.delete(p)
        sessao_db.commit()