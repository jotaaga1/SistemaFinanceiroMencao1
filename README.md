# Sistema Financeiro Simplificado

## Estrutura do projeto
```
.
├── app
│   ├── __init__.py
│   ├── config.py
│   ├── extensions.py
│   ├── models
│   │   └── entities.py
│   ├── routes
│   │   ├── users.py
│   │   ├── resource_types.py
│   │   ├── resources.py
│   │   ├── reservations.py
│   │   └── logs.py
│   └── services
│       └── reservation_service.py
├── instance
│   └── app.db
├── migrations
│   └── versions
│       └── c1a20331589f_initial_migration.py
├── .env.example
├── .gitignore
├── requirements.txt
└── run.py
```

## Modelagem do banco
Tabelas principais:

1. `users`
- `id` (PK)
- `name`
- `email` (UNIQUE)
- `created_at`

2. `resource_types`
- `id` (PK)
- `name` (UNIQUE)
- `description`

3. `resources`
- `id` (PK)
- `value`
- `classification`
- `resource_type_id` (FK -> `resource_types.id`)

4. `action_logs`
- `id` (PK)
- `action`
- `details`
- `created_at`

## Regras de negocio implementadas

1. Nao e permitido criar lancamento com valor menor ou igual a zero
2. Nao e permitido criar lancamento sem categoria associada
3. Nao e permitido criar lancamento com classificacao invalida (`entrada` ou `saida`)
4. Nao e permitido criar lancamento sem usuario associado
5. Eventos relevantes sao registrados em `action_logs`

## CRUD implementado
CRUD completo para:
- usuarios (`/users`)
- Categorias (`/resource-types`)
- Lancamentos (`/resources`)

Consulta de logs:
- `/logs`

## Rotas da aplicacao
### Health check
- `GET /api/health`

### Interface web
- `GET /`

### Usuarios
- `POST /users`
- `GET /users`
- `GET /users/<id>`
- `PUT /users/<id>`
- `DELETE /users/<id>`

### Categorias
- `POST /resource-types`
- `GET /resource-types`
- `GET /resource-types/<id>`
- `PUT /resource-types/<id>`
- `DELETE /resource-types/<id>`

### Lançamentos Financeiros
- `POST /resources`
- `GET /resources`
- `GET /resources/<id>`
- `PUT /resources/<id>`
- `DELETE /resources/<id>`

### Logs
- `GET /logs`

## Configuracao do ambiente
1. Criar e ativar ambiente virtual:
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

2. Instalar dependencias:
```powershell
pip install -r requirements.txt
```

3. Configurar variaveis de ambiente:
```powershell
copy .env.example .env
```

4. Rodar migrations:
```powershell
flask --app run.py db upgrade
```

5. Executar aplicacao:
```powershell
flask --app run.py run
```

A interface web ficara disponivel em `http://127.0.0.1:5000`.

## Sobre o script SQL
O arquivo `schema.sql` contem o script de `CREATE TABLE` equivalente a migration inicial.
