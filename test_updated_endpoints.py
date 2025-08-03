"""
Script para testar os endpoints atualizados
"""
import httpx
import json

BASE_URL = "http://localhost:8000"

def test_updated_endpoints():
    print("🧪 Testando endpoints atualizados...")
    
    # Primeiro, vamos criar alguns dados de teste rápidos
    print("\n📝 Criando dados de teste...")
    
    with httpx.Client() as client:
        # Criar usuário de teste
        user_data = {
            "username": "test_user_complete",
            "email": "test@example.com"
        }
        user_response = client.post(f"{BASE_URL}/users/", json=user_data)
        if user_response.status_code == 200:
            user = user_response.json()
            print(f"✅ Usuário criado: {user['username']} (ID: {user['id']})")
            
            # Criar alguns posts
            for i in range(5):
                post_data = {
                    "title": f"Post de teste {i+1}",
                    "content": f"Este é o conteúdo do post {i+1} para demonstrar a funcionalidade."
                }
                post_response = client.post(f"{BASE_URL}/posts/?user_id={user['id']}", json=post_data)
                if post_response.status_code == 200:
                    print(f"  ✅ Post {i+1} criado")
                else:
                    print(f"  ❌ Erro ao criar post {i+1}: {post_response.status_code}")
            
            # Testar endpoint completo do usuário
            print(f"\n👤 Testando GET /users/{user['id']} (endpoint completo)")
            user_complete_response = client.get(f"{BASE_URL}/users/{user['id']}")
            
            if user_complete_response.status_code == 200:
                data = user_complete_response.json()
                print("✅ Dados do usuário completo:")
                print(f"   - Username: {data.get('username')}")
                print(f"   - Total de posts: {data.get('total_posts', 0)}")
                print(f"   - Total de likes recebidos: {data.get('total_likes_received', 0)}")
                print(f"   - Total de likes dados: {data.get('total_likes_given', 0)}")
                print(f"   - Posts retornados: {len(data.get('posts', []))}")
                print(f"   - Likes dados retornados: {len(data.get('likes_given', []))}")
                
                if data.get('posts'):
                    print("   - Últimos posts:")
                    for post in data.get('posts', [])[:3]:
                        print(f"     • {post.get('title')} - {post.get('likes_count', 0)} likes")
            else:
                print(f"❌ Erro ao buscar usuário completo: {user_complete_response.status_code}")
        
        else:
            print(f"❌ Erro ao criar usuário: {user_response.status_code}")
        
        # Testar analytics overview
        print("\n📊 Testando /analytics/overview")
        analytics_response = client.get(f"{BASE_URL}/analytics/overview")
        if analytics_response.status_code == 200:
            data = analytics_response.json()
            print("✅ Analytics overview:")
            print(f"   - Total de usuários: {data.get('total_users', 0)}")
            print(f"   - Total de posts: {data.get('total_posts', 0)}")
            print(f"   - Total de likes: {data.get('total_likes', 0)}")
            print(f"   - Média de posts por usuário: {data.get('avg_posts_per_user', 0)}")
            print(f"   - Média de likes por post: {data.get('avg_likes_per_post', 0)}")
        else:
            print(f"❌ Erro no analytics: {analytics_response.status_code}")

if __name__ == "__main__":
    test_updated_endpoints()
