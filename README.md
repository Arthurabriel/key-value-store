# Key-Value Store

API HTTP em Python e FastAPI para guardar valores JSON por chave. O estado
fica em um dicionário em memória e é descartado quando o processo reinicia.
A configuração padrão usa um único worker para que as requisições compartilhem
o mesmo dicionário.

## Executar

Com Python 3.12 ou mais recente:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m uvicorn key_value_store.app:create_app --factory --port 8000
```

Com Docker:

```bash
docker build -t key-value-store .
docker run --rm -p 127.0.0.1:8000:8000 key-value-store
```

A documentação interativa fica em `http://127.0.0.1:8000/docs`.

## API

| Método e caminho | Comportamento |
| --- | --- |
| `GET /health` | Retorna `200` e `{"status":"ok"}` |
| `PUT /kv/{key}` | Cria ou substitui um valor com `{"value": ...}` e retorna `200` |
| `GET /kv/{key}` | Retorna o valor com `200` ou `404` se a chave estiver ausente |
| `DELETE /kv/{key}` | Remove a chave e retorna `204`, inclusive se ela já estiver ausente |

```bash
curl -X PUT http://127.0.0.1:8000/kv/destino \
  -H 'Content-Type: application/json' -d '{"value":{"cidade":"Campina Grande"}}'
curl http://127.0.0.1:8000/kv/destino
curl -i -X DELETE http://127.0.0.1:8000/kv/destino
```

## Código e testes

[app.py](key_value_store/app.py) cria a aplicação e define as quatro rotas.
O modelo `Entry` valida o corpo com Pydantic. Cada chamada a `create_app()`
cria um dicionário próprio. Os [testes](tests/test_key_value_api.py) exercitam
as rotas pela interface ASGI e verificam gravação, leitura, substituição,
remoção e rejeição de valores inválidos.

```bash
.venv/bin/python -m pip install -r requirements-test.txt
.venv/bin/python -m unittest discover -s tests -v
```
