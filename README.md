# NetCanvas

> Documentação centralizada de infraestrutura de rede com diagramas inteligentes, CMDB, cofre de credenciais e auditoria — self-hosted, open source e pensado para departamentos de TI.

[![License: AGPL-3.0](https://img.shields.io/badge/License-AGPL%20v3-blue.svg)](https://www.gnu.org/licenses/agpl-3.0)
[![Status](https://img.shields.io/badge/status-em%20desenvolvimento-orange)]()

## O que é

NetCanvas é uma plataforma self-hosted que transforma a forma como times de TI documentam infraestrutura. Em vez de manter diagramas no Visio, planilhas de IPs, senhas no KeePass e runbooks em wikis separados — tudo desconectado e sempre desatualizado — o NetCanvas centraliza tudo numa única fonte de verdade, onde **cada elemento do diagrama é um objeto vivo** com configuração, credenciais, documentação e histórico vinculados.

Clique num switch no diagrama: veja o modelo, IPs nas interfaces, credenciais (com permissão), runbooks de troubleshooting, e quem mexeu nele nos últimos 30 dias. Renomeie o ativo no CMDB: o nome atualiza em todos os diagramas automaticamente.

## Por que existe

As ferramentas existentes resolvem pedaços do problema:

- **Visio / Lucidchart / draw.io** desenham bonito mas os diagramas envelhecem desconectados da realidade
- **NetBox** é excelente para IPAM/DCIM mas a parte visual é fraca
- **Bitwarden / Vaultwarden** guardam senhas mas não conhecem sua topologia
- **Wikis** documentam mas não sabem o que é um switch

NetCanvas une essas peças num produto coeso, com diagramação visual rica como interface principal.

## Funcionalidades planejadas

- 🎨 **Editor de diagramas** drag-and-drop com viewport infinito, ícones de equipamentos de rede e auto-layout
- 🗄️ **CMDB com tipos polimórficos** — adicione novos tipos de ativos via UI, sem deploy
- 🌐 **IPAM nativo** com tipos `inet`/`cidr` do PostgreSQL, gestão de subnets e VLANs
- 🔐 **Cofre de credenciais** com envelope encryption (AES-256-GCM + KEK externa)
- 📚 **Documentação técnica** em Markdown vinculada a ativos, com anexos
- 👥 **Colaboração em tempo real** nos diagramas via CRDTs (estilo Figma)
- 📜 **Auditoria completa** com diffs estruturados e time-travel
- 🔍 **Descoberta automática** via SNMP, CDP e LLDP (fase 4)
- 🔑 **SSO/LDAP/SAML** para integração com AD corporativo
- 📤 **Exportação** para PNG, SVG, PDF e Visio
- 🌎 **Multi-site e multi-tenant** preparado para escalar de 50 a 10.000+ ativos

## Stack tecnológico

**Backend:** Python 3.12 + FastAPI + SQLAlchemy + Pydantic
**Frontend:** React 18 + TypeScript + Vite + React Flow + Y.js
**Banco:** PostgreSQL 16 (com `inet`, `cidr`, JSONB e full-text search)
**Cache/Realtime:** Redis 7
**Storage:** S3-compatível (MinIO recomendado para self-hosted)
**Deploy:** Docker Compose (padrão) ou Helm Chart (Kubernetes)

## Status do projeto

🚧 **Em desenvolvimento ativo — fase 1 (MVP).**

Roadmap por fases:

| Fase | Escopo | Status |
|------|--------|--------|
| 1 - MVP | Auth local, CMDB, IPAM, editor de diagramas, audit básico | 🚧 Em andamento |
| 2 - Cofre & Docs | Vault de credenciais, documentação Markdown, RBAC granular | 📋 Planejado |
| 3 - Colaboração | Edição multiusuário realtime, histórico visual de versões | 📋 Planejado |
| 4 - Integrações | LDAP/SSO, descoberta SNMP, webhooks, API pública estável | 📋 Planejado |
| 5 - Enterprise | Multi-tenancy nativo, HA, SAML, export para SIEM | 📋 Planejado |

## Quick start (desenvolvimento)

> ⚠️ Ainda não há release estável. Estas instruções valem para quem quer rodar a versão de desenvolvimento.

Pré-requisitos: Docker, Docker Compose, Git.

```bash
git clone https://github.com/SEU_USUARIO/netcanvas.git
cd netcanvas
cp .env.example .env
docker compose up -d
```

A interface estará em `http://localhost:8080`. Credenciais iniciais são exibidas no log do container `app` no primeiro start.

Para desenvolvimento local sem Docker:

```bash
# Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
alembic upgrade head
uvicorn netcanvas.main:app --reload

# Frontend (outro terminal)
cd frontend
npm install
npm run dev
```

## Arquitetura

NetCanvas é um **monolito modular**, não microsserviços. Os módulos têm fronteiras bem definidas (Identity, CMDB, Diagrams, Vault, Docs, Audit) e se comunicam via interfaces explícitas e um event bus interno. Quando algum módulo precisar escalar separadamente, pode ser extraído sem reescrever nada.

Documentação técnica detalhada:

- [Arquitetura geral](docs/architecture/overview.md)
- [Modelo de dados](docs/architecture/data-model.md)
- [Decisões arquiteturais (ADRs)](docs/adr/)
- [Modelo de ameaça do cofre](docs/security/threat-model.md)
- [Guia de contribuição](CONTRIBUTING.md)

## Como contribuir

Contribuições são bem-vindas! Antes de começar:

1. Leia o [CONTRIBUTING.md](CONTRIBUTING.md) para o fluxo de trabalho
2. Veja [issues marcadas com `good-first-issue`](https://github.com/SEU_USUARIO/netcanvas/labels/good-first-issue)
3. Para mudanças grandes, abra uma issue de discussão antes de codar
4. ADRs são obrigatórios para decisões arquiteturais relevantes

Áreas que precisam de ajuda:

- Pacotes de ícones para fabricantes específicos (Cisco, MikroTik, Ubiquiti, Aruba, Fortinet)
- Tradução para outros idiomas (i18n base já em PT-BR e EN)
- Documentação e tutoriais
- Testes de carga e perfis de uso

## Licença

[AGPL-3.0](LICENSE) — você pode usar, modificar e distribuir livremente, inclusive comercialmente, desde que mantenha o código aberto e propague a mesma licença, **incluindo quando oferecer como serviço de rede**. Essa escolha é deliberada: NetCanvas deve permanecer um bem comum da comunidade de TI.

## Comunidade

- 💬 [Discussions no GitHub](https://github.com/SEU_USUARIO/netcanvas/discussions)
- 🐛 [Reportar bugs](https://github.com/SEU_USUARIO/netcanvas/issues)
- 🔒 Vulnerabilidades de segurança: ver [SECURITY.md](SECURITY.md) (não abrir issue pública)

---

Feito com ❤️ por sysadmins, para sysadmins.
