<p align="center"><img src="docs/images/banner.svg" alt="jewelry-store-api" width="100%"></p>

# jewelry-store-api

Loja virtual de semijoias: **API FastAPI + PostgreSQL**, loja estática (HTML/CSS/JS) servida por Nginx e pagamentos **PIX e cartão via Mercado Pago**. Projeto de portfólio, com foco em fazer o fluxo de compra e pagamento de forma segura.

> **Dados 100% fictícios.** Marca, produtos, telefone e e-mails são inventados (`loja-demo.example`, `(00) 00000-0000`), e as imagens são ilustrações SVG próprias. Nenhum número, e-mail ou domínio real.

![Fluxo de pagamento](docs/images/fluxo-pagamento.svg)

## Destaques

- **Pedido de visitante protegido:** quem cria o pedido recebe um token que vale só para aquele pedido. Sem ele (ou sem ser o dono/admin), a API responde 404, então não dá para varrer ids e ler dados de outros clientes.
- **Webhook do Mercado Pago autenticado:** assinatura HMAC com tolerância de tempo, status e valor **reconsultados na API do Mercado Pago** (o corpo recebido não é confiável), valor conferido contra o pedido, baixa de estoque idempotente. Sem `MP_WEBHOOK_SECRET`, o webhook é recusado.
- **Sem segredos padrão:** a API não inicia sem `JWT_SECRET` de 32+ caracteres; não existe admin nem senha padrão; o Compose recusa subir sem as senhas.
- **Tokens com tipo:** access, refresh e pedido não se confundem; login com limite de tentativas (429) e resposta igual para usuário inexistente e senha errada.
- **Entrada validada:** quantidade 1–50, no máximo 50 itens, tamanhos máximos, senha de 10 a 72 caracteres.
- **117 testes** (pytest), com cada regra crítica validada removendo-a e conferindo que os testes falham; `pip-audit` sem vulnerabilidades conhecidas.
- Painel admin com escape de dados de clientes (XSS armazenado corrigido e verificado em navegador).

## Stack

| Camada | Tecnologia |
| --- | --- |
| Frontend | HTML5, CSS3 (custom properties), JavaScript ES Modules |
| Backend | Python 3.12, FastAPI, Uvicorn |
| ORM / migrações | SQLAlchemy 2, Alembic |
| Banco | PostgreSQL 16 (testes com SQLite em memória) |
| Pagamentos | Mercado Pago (PIX, cartão) |
| Servidor | Nginx (estático + proxy `/api`) |

## Como rodar

```bash
cp .env.example .env
# preencha .env: POSTGRES_*, JWT_SECRET (>= 32 caracteres), MP_ACCESS_TOKEN de TESTE,
# MP_WEBHOOK_SECRET e, para ter um admin, ADMIN_EMAIL + ADMIN_PASSWORD (>= 12 caracteres)
# gerar chave:  openssl rand -hex 32
docker compose up --build
```

- Loja: http://localhost:8080 (o Compose escuta só em localhost)
- Docs da API: http://localhost:8080/api/docs
- Saúde: http://localhost:8080/api/health

`SEED_DEMO_DATA=true` carrega o catálogo fictício. O primeiro admin vem de `ADMIN_EMAIL`/`ADMIN_PASSWORD` e só é criado se não existir admin; depois do primeiro acesso, remova essas variáveis.

### Testes

```bash
cd backend
pip install -r requirements-dev.txt
pytest -q
pip-audit -r requirements.txt
```

## Variáveis de ambiente

| Variável | Segredo? | Descrição |
| --- | --- | --- |
| `POSTGRES_USER` / `POSTGRES_DB` | não | Banco usado pela API |
| `POSTGRES_PASSWORD` | **sim** | Senha do banco |
| `JWT_SECRET` | **sim** | Chave dos tokens, no mínimo 32 caracteres |
| `MP_ACCESS_TOKEN` | **sim** | Token do Mercado Pago (use o de teste em desenvolvimento) |
| `MP_WEBHOOK_SECRET` | **sim** | Segredo do webhook; vazio = webhook recusado |
| `FRONTEND_URL` | não | Origem permitida no CORS e base dos links de retorno |
| `SEED_DEMO_DATA` | não | `true` carrega o catálogo fictício |
| `ADMIN_EMAIL` / `ADMIN_PASSWORD` | **sim** (senha) | Primeiro admin, opcional |

## Estrutura

```
backend/app/   main, config, core (segurança, acesso a pedidos, limitador), models, schemas, routers, services
backend/tests/ pytest (inclui test_seguranca_loja.py e test_webhook.py)
frontend/      home, páginas, painel admin, assets em SVG
nginx/         proxy /api e cabeçalhos de segurança
docs/images/   banner e diagrama
```

## Segurança

Leia [SECURITY.md](SECURITY.md): o que foi corrigido e, com a mesma ênfase, os **limites conhecidos** (fluxo real de pagamento não exercitado, tokens em `localStorage`, sem frete, entre outros).

## Licença

MIT. Veja [LICENSE](LICENSE).
