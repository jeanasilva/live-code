"""
Script para testar os novos endpoints da API
"""
import httpx
import json

BASE_URL = "http://localhost:8000"

def test_endpoints():
    print("🧪 Testando novos endpoints da API...")
    
    with httpx.Client() as client:
        # 1. Testar visão geral das estatísticas
        print("\n📊 Testando /analytics/overview")
        response = client.get(f"{BASE_URL}/analytics/overview")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Total de usuários: {data['total_users']}")
            print(f"✅ Total de posts: {data['total_posts']}")
            print(f"✅ Total de likes: {data['total_likes']}")
            print(f"✅ Média de posts por usuário: {data['avg_posts_per_user']}")
            print(f"✅ Média de likes por post: {data['avg_likes_per_post']}")
        else:
            print(f"❌ Erro: {response.status_code}")
        
        # 2. Testar endpoint de usuário com relacionamentos
        print("\n👤 Testando /users/1 (novo formato)")
        response = client.get(f"{BASE_URL}/users/1")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Usuário: {data['username']}")
            print(f"✅ Total de posts: {data['total_posts']}")
            print(f"✅ Total de likes recebidos: {data['total_likes_received']}")
            print(f"✅ Total de likes dados: {data['total_likes_given']}")
            print(f"✅ Posts recentes mostrados: {len(data['recent_posts'])}")
            print(f"✅ Likes dados recentes: {len(data['recent_likes_given'])}")
        else:
            print(f"❌ Erro: {response.status_code} - {response.text}")
        
        # 3. Testar endpoint completo de usuário
        print("\n� Testando /users/1/complete")
        response = client.get(f"{BASE_URL}/users/1/complete?posts_limit=5&likes_limit=3")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Usuário: {data['username']}")
            print(f"✅ Estatísticas:")
            stats = data['statistics']
            print(f"   - Posts: {stats['total_posts']}")
            print(f"   - Likes recebidos: {stats['total_likes_received']}")
            print(f"   - Likes dados: {stats['total_likes_given']}")
            
            if 'posts' in data:
                print(f"✅ Posts incluídos: {len(data['posts'])}")
                for i, post in enumerate(data['posts'][:3], 1):
                    print(f"   {i}. \"{post['title'][:40]}...\" - {post['likes_count']} likes")
            
            if 'likes_given' in data:
                print(f"✅ Likes dados incluídos: {len(data['likes_given'])}")
        else:
            print(f"❌ Erro: {response.status_code} - {response.text}")
        
        # 4. Testar ranking de usuários mais curtidos
        print("\n🏆 Testando /users/top-liked")
        response = client.get(f"{BASE_URL}/users/top-liked?limit=5")
        if response.status_code == 200:
            data = response.json()
            print("✅ Top 5 usuários mais curtidos:")
            for i, user in enumerate(data, 1):
                print(f"   {i}. {user['username']} - {user['total_likes']} likes")
        else:
            print(f"❌ Erro: {response.status_code} - {response.text}")
        
        # 5. Testar ranking de usuários mais ativos
        print("\n� Testando /users/most-active")
        response = client.get(f"{BASE_URL}/users/most-active?limit=5")
        if response.status_code == 200:
            data = response.json()
            print("✅ Top 5 usuários mais ativos:")
            for i, user in enumerate(data, 1):
                print(f"   {i}. {user['username']} - {user['total_posts']} posts")
        else:
            print(f"❌ Erro: {response.status_code} - {response.text}")
        
        # 6. Testar posts mais curtidos
        print("\n❤️ Testando /posts/most-liked")
        response = client.get(f"{BASE_URL}/posts/most-liked?limit=3")
        if response.status_code == 200:
            data = response.json()
            print("✅ Top 3 posts mais curtidos:")
            for i, post in enumerate(data, 1):
                print(f"   {i}. \"{post['title'][:50]}...\" por {post['author_username']} - {post['likes_count']} likes")
        else:
            print(f"❌ Erro: {response.status_code} - {response.text}")
        
        # 7. Testar posts de usuário com paginação
        print("\n📝 Testando /users/1/posts/paginated")
        response = client.get(f"{BASE_URL}/users/1/posts/paginated?page=1&per_page=5&order_by=likes_count&order_dir=desc")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Posts do usuário {data['user']['username']} (paginado):")
            print(f"   Total: {data['posts']['total']} posts")
            for post in data['posts']['items']:
                print(f"   - \"{post['title'][:40]}...\" - {post['likes_count']} likes")
        else:
            print(f"❌ Erro: {response.status_code} - {response.text}")

if __name__ == "__main__":
    test_endpoints()
