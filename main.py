from datetime import datetime, timezone
from enum import Enum

from fastapi import FastAPI, HTTPException, Response, status
from pydantic import BaseModel, Field


class Prioridade(str, Enum):
    normal = "normal"
    prioridade = "prioridade"


class FilaCreate(BaseModel):
    nome: str = Field(min_length=1, max_length=120)
    prioridade: Prioridade = Prioridade.normal


class FilaUpdate(FilaCreate):
    id: int = Field(gt=0)


class FilaItem(BaseModel):
    id: int
    nome: str
    prioridade: Prioridade
    criado_em: datetime


app = FastAPI(
    title="API da Fila de Atendimento",
    description="API para gerenciamento da fila de atendimento presencial.",
    version="1.0.0",
)

_fila: dict[int, FilaItem] = {}
_proximo_id = 1


def _listar_fila() -> list[FilaItem]:
    return sorted(
        _fila.values(),
        key=lambda item: (
            item.prioridade != Prioridade.prioridade,
            item.id,
        ),
    )


@app.get("/fila", response_model=list[FilaItem])
def obter_fila() -> list[FilaItem]:
    return _listar_fila()


@app.get("/fila/{fila_id}", response_model=FilaItem)
def obter_item_fila(fila_id: int) -> FilaItem:
    item = _fila.get(fila_id)
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pessoa não encontrada na fila.",
        )
    return item


@app.post(
    "/fila",
    response_model=FilaItem,
    status_code=status.HTTP_201_CREATED,
)
def adicionar_fila(dados: FilaCreate) -> FilaItem:
    global _proximo_id

    item = FilaItem(
        id=_proximo_id,
        nome=dados.nome.strip(),
        prioridade=dados.prioridade,
        criado_em=datetime.now(timezone.utc),
    )
    if not item.nome:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="O nome não pode conter apenas espaços.",
        )

    _fila[item.id] = item
    _proximo_id += 1
    return item


@app.put("/fila", response_model=FilaItem)
def atualizar_fila(dados: FilaUpdate) -> FilaItem:
    item_atual = _fila.get(dados.id)
    if item_atual is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pessoa não encontrada na fila.",
        )

    nome = dados.nome.strip()
    if not nome:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="O nome não pode conter apenas espaços.",
        )

    item_atualizado = item_atual.model_copy(
        update={"nome": nome, "prioridade": dados.prioridade}
    )
    _fila[dados.id] = item_atualizado
    return item_atualizado


@app.delete("/fila/{fila_id}", status_code=status.HTTP_204_NO_CONTENT)
def remover_fila(fila_id: int) -> Response:
    if _fila.pop(fila_id, None) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pessoa não encontrada na fila.",
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
