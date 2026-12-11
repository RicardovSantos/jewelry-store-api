# Segurança

Projeto de portfólio com **dados fictícios**. Foi endurecido e testado, mas não foi auditado por terceiros nem posto em produção. Leia os limites antes de usar com dados reais.

## Como reportar uma vulnerabilidade

Use o **Private vulnerability reporting** do GitHub (aba *Security* → *Report a vulnerability*). Não abra issue pública com detalhes de exploração.

## O que o projeto faz

- **Webhook do Mercado Pago:** exige `x-signature` válida (HMAC-SHA256 do manifest, janela de 10 min). Sem `MP_WEBHOOK_SECRET`, responde 503. O status e o valor vêm de uma consulta à API do Mercado Pago, não do corpo recebido; se o valor não bate com o pedido, não marca como pago. A baixa de estoque é idempotente.
- **Pedidos:** o preço é calculado no servidor a partir do banco. Quantidade é limitada de 1 a 50; lista de itens de 1 a 50. Ler ou pagar um pedido exige o token daquele pedido (`X-Order-Token`, 24 h), ser o dono logado ou admin; qualquer outro caso retorna 404.
- **Autenticação:** tokens têm tipo (access, refresh, pedido) e não se substituem. Senhas com bcrypt, 10 a 72 caracteres. Login: 5 falhas em 10 min por IP+e-mail resultam em 429; resposta idêntica para usuário inexistente e senha errada, com custo de verificação equivalente.
- **Sem segredos padrão:** `JWT_SECRET` ausente ou com menos de 32 caracteres impede a API de iniciar. Não há admin padrão: o primeiro admin vem de variáveis de ambiente (senha mínima de 12) e só se não houver admin. O catálogo demo é opt-in.
- **Cadastro** não aceita `is_admin`.
- **Painel admin:** dados de clientes são escapados antes de ir para o HTML (havia XSS armazenado; corrigido e verificado em navegador).
- **Infra:** banco sem porta no host, API só acessível via Nginx, Nginx em `127.0.0.1`, contêiner da API sem root, cabeçalhos `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, CORS restrito a uma origem e a métodos/cabeçalhos específicos.
- **Dependências:** `pip-audit` no CI e Dependabot. Foram trocados `python-jose` (CVEs) por PyJWT e atualizadas FastAPI/Starlette.

## Limites conhecidos (honestos)

1. **O fluxo real com o Mercado Pago não foi exercitado.** Os testes mockam a consulta à API. A assinatura segue o formato documentado, mas não foi conferida contra um webhook real. No cartão (Checkout Pro), o `provider_payment_id` gravado é o id da *preference*; a associação ao pagamento depende de `external_reference`, e esse caminho só foi testado com mock.
2. **Tokens em `localStorage`** (cliente e admin): expostos a qualquer XSS. O painel foi corrigido, mas a loja ainda monta HTML com `innerHTML` em várias páginas (nomes de produto vêm do admin, não de visitantes). Falta uma CSP.
3. **Refresh token não é revogável** e o logout só apaga o token do navegador.
4. **Limitador de login em memória**: reinicia com o processo, não é compartilhado entre instâncias e depende do IP real chegar à API (atrás de proxy, configure o encaminhamento).
5. **Sem limite de taxa** em cadastro, newsletter, contato e criação de pedidos (spam e pedidos falsos são possíveis). Cupom: o uso é contado na criação do pedido, não no pagamento, e há corrida possível sob carga.
6. **CPF, telefone e endereço dos clientes ficam em texto no banco**, sem criptografia em repouso nem política de retenção/LGPD (exclusão, anonimização).
7. **Sem frete, nota fiscal ou e-mail transacional**; `/api/contact` só confirma o recebimento.
8. **Sem TLS embutido.** Ponha um proxy HTTPS na frente antes de expor.
9. **Docker Compose não foi executado** no ambiente em que isto foi preparado (sem daemon). A imagem da API é construída no CI.
10. **Migrações:** não há migrações Alembic versionadas; o esquema vem de `create_all` no seed. Para produção, gere migrações.
