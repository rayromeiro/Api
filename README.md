# API da Fila de Atendimento

API REST em FastAPI para cadastrar, consultar, atualizar e remover pessoas de
uma fila de atendimento presencial. Os dados ficam em memória e são perdidos
quando o processo da API é reiniciado.

## Executar localmente

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload
```

Documentação interativa: <http://127.0.0.1:8000/docs>.

## Publicar no Heroku

O projeto inclui um `Procfile` para iniciar o servidor na porta fornecida pela
plataforma. Para publicar, é necessário ter uma conta Heroku, o Heroku CLI e
Git instalados e autenticados.

Na pasta do projeto, inicialize um repositório Git se ainda não houver um,
crie a aplicação Heroku e envie o código:

```powershell
git init
git add main.py requirements.txt README.md Procfile
git commit -m "API da fila de atendimento"
heroku login
heroku create nome-unico-da-aplicacao
git push heroku main
```

Se sua branch principal se chamar `master`, use `git push heroku master`.
Depois da publicação, a documentação estará disponível em
`https://nome-unico-da-aplicacao.herokuapp.com/docs`.

O armazenamento desta versão é em memória: reinicializações e novas instâncias
da aplicação podem limpar ou não compartilhar a fila. Para uso real, substitua
esse armazenamento por um banco de dados persistente.

## Endpoints

| Método | Caminho | Descrição |
| --- | --- | --- |
| `GET` | `/fila` | Lista a fila. Prioritários vêm primeiro; dentro de cada prioridade, a ordem de chegada é mantida. |
| `GET` | `/fila/{id}` | Consulta uma pessoa pelo identificador. |
| `POST` | `/fila` | Adiciona uma pessoa à fila. |
| `PUT` | `/fila` | Atualiza nome e prioridade; o `id` deve ser enviado no corpo. |
| `DELETE` | `/fila/{id}` | Remove uma pessoa da fila. |

O corpo de `POST` aceita `nome` e `prioridade`. A prioridade pode ser `normal`
ou `prioridade`; se omitida, será `normal`.

```json
{
  "nome": "Ana Silva",
  "prioridade": "prioridade"
}
```

O corpo de `PUT` inclui o identificador e os mesmos campos:

```json
{
  "id": 1,
  "nome": "Ana Silva",
  "prioridade": "normal"
}
```

As respostas de criação e consulta incluem `id`, `nome`, `prioridade` e
`criado_em`. Um identificador inexistente retorna HTTP `404`; entradas
inválidas retornam HTTP `422`.
