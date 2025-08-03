# Instruções para Popular o Banco de Dados via DBeaver

## 📋 Resumo
- **1000 usuários** criados
- **1.000.000 posts** (1000 posts por usuário)
- **~50.000.000 likes** (média de 50 likes por post)

## 🗂️ Arquivos Gerados

### 1. Scripts de Setup Inicial
- `populate_sql.sql` - Script inicial básico
- `populate_complete.sql` - Script completo com primeiro batch

### 2. Scripts de Batches (Execute em ordem)
- `batch_01_users_001_050.sql` - Usuários 1-50 (50.000 posts)
- `batch_02_users_051_100.sql` - Usuários 51-100 (50.000 posts)
- `batch_03_users_101_150.sql` - Usuários 101-150 (50.000 posts)
- ... (até batch_20)
- `batch_20_users_951_1000.sql` - Usuários 951-1000 (50.000 posts)

### 3. Script de Likes
- `populate_likes.sql` - Cria likes aleatórios nos posts

## 🚀 Como Executar no DBeaver

### Passo 1: Conectar ao Banco
1. Abra o DBeaver
2. Conecte ao banco SQLite: `c:\Projetos\live-code\backend\blog.db`

### Passo 2: Criar Usuários (Executar UMA VEZ)
```sql
-- Execute APENAS este bloco primeiro para criar os usuários:

PRAGMA journal_mode = WAL;
PRAGMA synchronous = NORMAL;
PRAGMA cache_size = 10000;

-- Criar tabela de números auxiliar
CREATE TEMPORARY TABLE IF NOT EXISTS temp_numbers AS
WITH RECURSIVE number_series(x) AS (
    SELECT 1
    UNION ALL
    SELECT x + 1 FROM number_series WHERE x <= 1000
)
SELECT x FROM number_series;

-- Inserir 1000 usuários
INSERT INTO users (username, email, created_at, updated_at)
SELECT 
    'user_' || PRINTF('%04d', x) as username,
    'user' || x || '@example.com' as email,
    datetime('now', '-' || (RANDOM() % 365) || ' days', '-' || (RANDOM() % 24) || ' hours') as created_at,
    datetime('now', '-' || (RANDOM() % 30) || ' days', '-' || (RANDOM() % 24) || ' hours') as updated_at
FROM temp_numbers;

SELECT 'Usuários criados: ' || COUNT(*) FROM users;
```

### Passo 3: Executar Batches de Posts
Execute os arquivos `batch_XX` em ordem:

1. **batch_01_users_001_050.sql** (50.000 posts)
2. **batch_02_users_051_100.sql** (50.000 posts)
3. **batch_03_users_101_150.sql** (50.000 posts)
4. ... continue até ...
5. **batch_20_users_951_1000.sql** (50.000 posts)

### Passo 4: Criar Likes
Execute `populate_likes.sql` após todos os posts estarem criados.

## ⏱️ Tempo Estimado
- **Usuários**: ~1 segundo
- **Cada batch de posts**: ~2-5 minutos
- **Total para posts**: ~1-2 horas
- **Likes**: ~30-60 minutos

## 📊 Monitoramento
Após cada batch, execute para verificar progresso:
```sql
-- Verificar progresso geral
SELECT 
    (SELECT COUNT(*) FROM users) as total_users,
    (SELECT COUNT(*) FROM posts) as total_posts,
    (SELECT COUNT(*) FROM likes) as total_likes;

-- Verificar últimos posts criados
SELECT 
    MAX(user_id) as ultimo_user_com_posts,
    COUNT(*) as posts_total
FROM posts;
```

## 🔧 Configurações de Performance
Para melhor performance no DBeaver:
```sql
PRAGMA journal_mode = WAL;
PRAGMA synchronous = NORMAL;
PRAGMA cache_size = 10000;
PRAGMA temp_store = MEMORY;
```

## 🆘 Em Caso de Problemas

### Se o DBeaver travar:
1. Feche e reabra o DBeaver
2. Execute a query de verificação para ver onde parou
3. Continue do próximo batch

### Para limpar e recomeçar:
```sql
DELETE FROM likes;
DELETE FROM posts;
DELETE FROM users;
DELETE FROM sqlite_sequence WHERE name IN ('users', 'posts', 'likes');
```

### Para verificar integridade:
```sql
-- Verificar se todos os usuários têm 1000 posts
SELECT 
    user_id, 
    COUNT(*) as post_count 
FROM posts 
GROUP BY user_id 
HAVING COUNT(*) != 1000;

-- Se retornar vazio, está tudo correto!
```

## 📈 Estatísticas Finais Esperadas
- **1.000 usuários** únicos
- **1.000.000 posts** (1000 por usuário)
- **~50.000.000 likes** (média de 50 por post)
- **Tamanho do banco**: ~2-3 GB

## 🎯 Próximos Passos
Após popular o banco, teste os endpoints:
- `GET /users/with-relationships` - Lista usuários com posts e likes
- `GET /users/{user_id}` - Usuário específico com todos os relacionamentos
- `GET /posts/paginated` - Posts paginados
- `GET /analytics/overview` - Estatísticas gerais
