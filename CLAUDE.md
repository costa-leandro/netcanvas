# CLAUDE.md

Este arquivo orienta o Claude Code (claude.ai/code) ao trabalhar neste repositório. Ele resume decisões arquiteturais já tomadas, convenções de código e contexto que economiza explicações em cada sessão.

## Sobre o projeto

NetCanvas é uma plataforma self-hosted open source para departamentos de TI documentarem infraestrutura de rede de forma centralizada. O foco principal é **diagramação visual rica**, com CMDB, IPAM, cofre de credenciais, documentação técnica e auditoria orbitando ao redor. O diferencial é que cada nó num diagrama é uma referência viva a um ativo no CMDB — não uma cópia estática.

Público-alvo: sysadmins e engenheiros de rede em empresas pequenas a grandes (de 50 a 10.000+ dispositivos). Linguagem padrão da UI e da documentação: **português do Brasil**, com inglês como segundo idioma. Comentários no código e mensagens de commit em **inglês**.

## Decisões arquiteturais (não revisitar sem ADR)

Estas decisões foram tomadas conscientemente. Não as questione em mudanças incrementais; se houver motivo forte para reverter, abra um ADR em `docs/adr/`.

- **Monolito modular, não microsserviços.** Os módulos (Identity, CMDB, Diagrams, Vault, Docs, Audit) têm fronteiras claras e se comunicam via interfaces e event bus interno, mas rodam num único processo. Microsserviços viriam só quando um módulo específico precisar escalar separadamente.
- **PostgreSQL 16+ como único banco.** Aproveitar `inet`/`cidr` para IPs/subnets, JSONB para atributos polimórficos, full-text search nativo. Nada de MongoDB, nada de bancos auxiliares para "metadados".
- **Ativos polimórficos via `asset_type` + `attributes` JSONB.** Não criar tabelas separadas para switch, router, servidor, etc. Cada `asset_type` define um JSON Schema que valida `attributes`. Adicionar novo tipo de equipamento é cadastro via UI, não migration.
- **`diagram_node` referencia `asset` por FK, não duplica dados.** Posição e estilo visual ficam no nó; nome, IPs, etc. vêm do ativo em runtime. Renomear ativo reflete em todos os diagramas.
- **Event sourcing leve no audit log.** Toda mutação relevante grava um evento com diff JSONB. Não é event sourcing puro (estado atual fica nas tabelas), mas o histórico permite reconstruir e auditar.
- **CRDTs (Y.js + y-py) para colaboração realtime.** Servidor é relay, não autoridade. Conflitos resolvem automaticamente. Implementar a partir da fase 3.
- **Envelope encryption no Vault.** Cada credencial cifrada com DEK única (AES-256-GCM); DEKs cifradas por KEK externa (HashiCorp Vault, age, ou arquivo isolado). KEK **nunca** no banco.
- **Server-side encryption no Vault, não zero-knowledge.** Permite uso em descoberta automática e workflows server-side. Quem precisa de zero-knowledge usa Bitwarden separado.
- **Single-tenant na v1, schema preparado para multi-tenant.** Toda tabela já tem `organization_id` mesmo que sempre seja o mesmo valor. Multi-tenant vira feature flag na fase 5 sem migration dolorosa.
- **AGPL-3.0.** Garante que forks SaaS também sejam open source. Não aceitar PRs com licenças incompatíveis.

## Stack e versões

- Python 3.12+
- Node.js 20+ (para frontend)
- PostgreSQL 16+
- Redis 7+
- Docker 24+ / Docker Compose v2

Bibliotecas-chave do backend: `fastapi`, `sqlalchemy[asyncio]`, `alembic`, `pydantic` v2, `argon2-cffi`, `cryptography`, `httpx`, `redis`, `python-jose` (JWT), `pysnmp` (fase 4), `napalm` (fase 4).

Bibliotecas-chave do frontend: `react`, `react-router`, `@xyflow/react` (React Flow), `yjs`, `y-websocket`, `tanstack-query`, `zod`, `tailwindcss`, `shadcn/ui`.

## Estrutura do repositório

```
netcanvas/
├── backend/
│   ├── netcanvas/
│   │   ├── main.py                 # entry point FastAPI
│   │   ├── config.py               # settings via Pydantic
│   │   ├── core/                   # shared: db, events, errors, logging
│   │   ├── modules/
│   │   │   ├── identity/           # auth, users, roles, RBAC
│   │   │   ├── cmdb/               # assets, sites, interfaces, IPAM
│   │   │   ├── diagrams/           # canvas, nodes, edges, realtime
│   │   │   ├── vault/              # credenciais cifradas
│   │   │   ├── docs/               # markdown, anexos
│   │   │   └── audit/              # event log, diffs
│   │   └── api/                    # routers REST + WebSocket
│   ├── alembic/                    # migrations
│   ├── tests/
│   └── pyproject.toml
├── frontend/
│   ├── src/
│   │   ├── features/               # mesma divisão dos módulos backend
│   │   ├── components/             # shadcn/ui + custom
│   │   ├── lib/                    # api client, hooks, utils
│   │   └── routes/
│   ├── public/
│   └── package.json
├── docs/
│   ├── architecture/
│   ├── adr/                        # Architecture Decision Records
│   └── security/
├── docker/
│   ├── Dockerfile.backend
│   ├── Dockerfile.frontend
│   └── docker-compose.yml
├── .env.example
├── CLAUDE.md                       # este arquivo
├── README.md
└── CONTRIBUTING.md
```

Cada módulo do backend segue o mesmo layout interno:

```
modules/<nome>/
├── models.py          # SQLAlchemy ORM
├── schemas.py         # Pydantic (input/output)
├── service.py         # lógica de negócio (sem HTTP, sem ORM direto)
├── repository.py      # acesso ao banco
├── router.py          # endpoints FastAPI deste módulo
├── events.py          # eventos publicados/consumidos
└── tests/
```

**Regra de ouro:** módulos não importam uns dos outros diretamente. Comunicação cross-module passa por eventos (assíncrono) ou interfaces declaradas em `core/contracts/` (síncrono). Isso preserva a fronteira para extração futura.

## Convenções de código

### Python (backend)

- Type hints obrigatórios em assinaturas públicas. `mypy --strict` deve passar.
- Formatação: `ruff format` (linha 100). Lint: `ruff check`. Sem exceções silenciadas.
- Nomes em snake_case; classes em PascalCase; constantes em UPPER_SNAKE.
- Async por padrão. Funções síncronas só quando há motivo (CPU-bound puro).
- Sem `print` — usar logger via `core.logging.get_logger(__name__)`.
- Pydantic v2 para validação de I/O; SQLAlchemy ORM para persistência. Não misturar (não retornar ORM models pela API).
- Repository pattern: services chamam repositories, repositories falam com o ORM. Services nunca importam SQLAlchemy diretamente.
- Errors: levantar exceções tipadas de `core/errors.py`. Routers convertem para HTTP via exception handlers globais.

### TypeScript (frontend)

- `strict: true` no tsconfig. Sem `any` sem justificativa em comentário.
- Componentes em PascalCase, hooks em camelCase com prefixo `use`.
- Estado servidor via TanStack Query; estado local via `useState`/`useReducer`. Evitar Redux.
- Validação de forms com `zod` + `react-hook-form`.
- Tailwind para estilo; shadcn/ui para componentes base. Sem CSS-in-JS, sem styled-components.
- Imports absolutos via `@/` (configurado no Vite e tsconfig).

### SQL e migrations

- Migrations sempre via Alembic — nunca SQL ad-hoc no banco.
- Toda migration é reversível (`upgrade` e `downgrade` implementados).
- Migrations destrutivas (drop column, drop table) exigem ADR.
- Nomes de tabelas no plural snake_case (`assets`, `audit_logs`).
- Toda tabela tem `id UUID PRIMARY KEY DEFAULT gen_random_uuid()`, `created_at`, `updated_at`, `organization_id` (FK ou NOT NULL com default na v1).
- Soft delete via `deleted_at TIMESTAMPTZ NULL` em entidades que podem ser referenciadas historicamente. Hard delete apenas em tabelas claramente transientes.

### API REST

- Versionada via prefixo `/api/v1/`.
- Recursos no plural: `/api/v1/assets`, `/api/v1/diagrams`.
- Erros seguem o formato Problem Details for HTTP APIs (RFC 9457).
- Listagens sempre paginadas (cursor-based para listas grandes; offset para listas curtas).
- IDs em UUIDs v4 (string canônica). Sem IDs sequenciais expostos.
- WebSocket em `/ws/diagrams/{id}` para colaboração; payload Y.js binário.

### Commits e PRs

- Conventional Commits: `feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `chore:`. Escopo opcional: `feat(cmdb): ...`.
- Mensagens em inglês.
- Um PR resolve uma coisa. PRs gigantes são rejeitados — peça para fatiar.
- Todo PR roda CI: lint, type check, testes, migrations up+down em banco limpo.
- PRs que mudam schema ou contratos públicos exigem entrada no CHANGELOG.

## Segurança — pontos não negociáveis

Estes itens têm impacto crítico. Em qualquer dúvida, errar para o lado conservador e perguntar.

- **Senhas de usuários:** Argon2id com parâmetros do OWASP Cheat Sheet atual (revisar anualmente).
- **Tokens de sessão:** JWT curto (15min) + refresh token rotativo armazenado server-side em Redis. Nunca JWT longo.
- **Cofre:** plaintext de credenciais nunca trafega em logs, nunca aparece em respostas de listagem, nunca é cacheado. Decifrar só sob demanda explícita do endpoint `GET /api/v1/credentials/{id}/reveal`, com auditoria obrigatória.
- **KEK:** lida na inicialização, mantida em memória do processo. Nunca persistida em disco do app. Rotation documentada.
- **Audit log:** append-only. Sem endpoint de delete. Mesmo admins não podem editar audit. Backup do audit é separado.
- **Headers de segurança:** CSP estrita, HSTS, X-Frame-Options, X-Content-Type-Options no reverse proxy.
- **Rate limiting:** em login, em revelação de credencial, em endpoints públicos. Via Redis.
- **Inputs:** validar com Pydantic/Zod **antes** de qualquer lógica. Nunca confiar em payload do cliente.
- **SQL:** apenas via ORM ou parametrizadas. Zero string concatenation com input do usuário.
- **Uploads:** validar tipo e tamanho; armazenar em object storage com nomes UUID; nunca servir do filesystem do app.

## Como o Claude Code deve trabalhar aqui

### Antes de começar uma tarefa

1. Ler este arquivo inteiro (já está fazendo).
2. Se a tarefa toca um módulo, ler `modules/<nome>/README.md` se existir.
3. Verificar se há ADR relevante em `docs/adr/`.
4. Rodar `git status` e `git log --oneline -20` para entender o estado atual.
5. Para mudanças não-triviais, propor o plano antes de codar.

### Durante a implementação

- Mudanças pequenas e focadas. Se uma tarefa cresceu, parar e propor fatiamento.
- Testes acompanham código novo. Cobertura mínima 80% no backend, 70% no frontend.
- Migrations vêm com seed de dados de teste quando aplicável.
- Se precisar de uma dependência nova, justificar (tamanho, manutenção, alternativas).
- Não inventar APIs. Se algo precisar de uma biblioteca não familiar, ler a documentação real.

### Comandos úteis

```bash
# Backend
cd backend
uvicorn netcanvas.main:app --reload          # dev server
pytest                                        # testes
pytest --cov=netcanvas                        # com cobertura
ruff check . && ruff format --check .         # lint
mypy netcanvas                                # type check
alembic revision --autogenerate -m "msg"     # nova migration
alembic upgrade head                          # aplica migrations
alembic downgrade -1                          # reverte última

# Frontend
cd frontend
npm run dev                                   # dev server
npm run build                                 # build prod
npm run test                                  # vitest
npm run lint                                  # eslint
npm run typecheck                             # tsc --noEmit

# Stack completa
docker compose up -d                          # sobe tudo
docker compose logs -f app                    # logs do backend
docker compose exec db psql -U netcanvas      # psql no container
```

### O que NÃO fazer

- Não criar microsserviços. Adicionar um novo módulo é criar pasta em `modules/`.
- Não introduzir um segundo banco de dados sem ADR.
- Não usar ORM no frontend (sim, já vi acontecer). Frontend fala REST/WebSocket apenas.
- Não armazenar segredos em variáveis com nomes genéricos. KEK, JWT secret, DB password — cada um com env var dedicada.
- Não retornar SQLAlchemy models diretamente da API. Sempre passar por schema Pydantic.
- Não logar payloads que possam conter credenciais ou PII. Logger tem filtro, mas pensar antes de logar.
- Não escrever testes que dependem de ordem de execução ou de banco compartilhado.
- Não fazer `git push --force` em branches compartilhadas.
- Não commitar `.env`, dumps de banco, ou qualquer coisa em `secrets/`.

## Estado atual do desenvolvimento

Atualizar esta seção a cada milestone significativo.

**Fase atual:** 1 — MVP

**Próximas tarefas prioritárias:**

1. Setup inicial do projeto (estrutura de pastas, `pyproject.toml`, `package.json`, Docker Compose básico)
2. Modelagem inicial: `organizations`, `sites`, `asset_types`, `assets`, `interfaces`, `subnets`, `ip_addresses`
3. Auth local (registro inicial, login, JWT, refresh token)
4. CRUD básico de sites e assets via API
5. Frontend mínimo: login, listagem de assets, criação manual
6. Editor de diagramas v0 com React Flow (nós manuais, sem persistência ainda)
7. Persistência de diagramas (canvas_data como JSONB)
8. Vinculação `diagram_node` ↔ `asset`
9. Audit log básico
10. Exportação para PNG/SVG

**Decisões pendentes (precisam de ADR antes de implementar):**

- Estratégia exata de auto-layout (ELK.js vs dagre vs custom). ELK é mais poderoso mas pesado.
- Formato canônico de export para Visio (precisamos? .vsdx é binário OOXML complexo).
- Mecanismo de plugins/extensões (fase 4+) — Python entry points? WASM? deixar para depois.

## Glossário

- **Ativo / Asset:** qualquer item físico ou lógico documentado (switch, servidor, VM, AP, no-break).
- **CMDB:** Configuration Management Database — o catálogo de ativos e suas relações.
- **IPAM:** IP Address Management — gestão de subnets, VLANs, alocação de IPs.
- **DEK:** Data Encryption Key — chave única por credencial.
- **KEK:** Key Encryption Key — chave-mestre que cifra as DEKs, mantida fora do banco.
- **CRDT:** Conflict-free Replicated Data Type — estrutura de dados que permite edição concorrente sem coordenação central.
- **ADR:** Architecture Decision Record — documento curto que registra uma decisão arquitetural e seu contexto.
- **RBAC:** Role-Based Access Control — controle de acesso baseado em papéis.
