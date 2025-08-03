#!/usr/bin/env python3
"""
Script de teste para comparar performance do endpoint otimizado
"""

import asyncio
import time
import httpx
from typing import Dict, Any

async def test_endpoint_performance():
    """Testa a performance do endpoint otimizado"""
    
    base_url = "http://localhost:8000"
    
    # Configurações de teste
    test_cases = [
        {
            "name": "Básico - 10 usuários, sem relacionamentos",
            "params": {
                "page": 1,
                "per_page": 10,
                "include_posts": False,
                "include_likes": False
            }
        },
        {
            "name": "Médio - 10 usuários com posts",
            "params": {
                "page": 1,
                "per_page": 10,
                "include_posts": True,
                "include_likes": False,
                "posts_limit": 5
            }
        },
        {
            "name": "Completo - 10 usuários com posts e likes",
            "params": {
                "page": 1,
                "per_page": 10,
                "include_posts": True,
                "include_likes": True,
                "posts_limit": 10,
                "likes_limit": 10
            }
        },
        {
            "name": "Paginação - Página 50",
            "params": {
                "page": 50,
                "per_page": 20,
                "include_posts": True,
                "include_likes": True,
                "posts_limit": 5,
                "likes_limit": 5
            }
        }
    ]
    
    print("🚀 Testando performance do endpoint otimizado")
    print("=" * 60)
    
    async with httpx.AsyncClient() as client:
        for test_case in test_cases:
            print(f"\n📊 {test_case['name']}")
            print("-" * 40)
            
            try:
                start_time = time.time()
                
                response = await client.get(
                    f"{base_url}/users/with-relationships",
                    params=test_case['params'],
                    timeout=30.0
                )
                
                end_time = time.time()
                elapsed = end_time - start_time
                
                if response.status_code == 200:
                    data = response.json()
                    
                    print(f"✅ Status: {response.status_code}")
                    print(f"⏱️  Tempo: {elapsed:.3f}s")
                    print(f"👥 Usuários retornados: {len(data.get('items', []))}")
                    print(f"📄 Página: {data.get('page', 'N/A')}/{data.get('pages', 'N/A')}")
                    print(f"📊 Total de usuários: {data.get('total', 'N/A'):,}")
                    
                    if data.get('items'):
                        first_user = data['items'][0]
                        print(f"📝 Posts do 1º usuário: {len(first_user.get('posts', []))}")
                        print(f"❤️  Likes do 1º usuário: {len(first_user.get('likes_given', []))}")
                    
                    perf_info = data.get('performance_info', {})
                    if perf_info:
                        print(f"🔧 Include posts: {perf_info.get('include_posts', 'N/A')}")
                        print(f"🔧 Include likes: {perf_info.get('include_likes', 'N/A')}")
                    
                else:
                    print(f"❌ Status: {response.status_code}")
                    print(f"⏱️  Tempo: {elapsed:.3f}s")
                    print(f"📄 Erro: {response.text}")
                    
            except httpx.TimeoutException:
                print(f"⏰ Timeout após 30 segundos")
            except Exception as e:
                print(f"❌ Erro: {e}")

async def test_pagination_sequence():
    """Testa uma sequência de páginas para verificar consistência"""
    
    print("\n🔄 Testando sequência de paginação")
    print("=" * 40)
    
    base_url = "http://localhost:8000"
    
    async with httpx.AsyncClient() as client:
        for page in range(1, 6):  # Páginas 1 a 5
            try:
                start_time = time.time()
                
                response = await client.get(
                    f"{base_url}/users/with-relationships",
                    params={
                        "page": page,
                        "per_page": 5,
                        "include_posts": True,
                        "include_likes": False,
                        "posts_limit": 3
                    },
                    timeout=10.0
                )
                
                end_time = time.time()
                elapsed = end_time - start_time
                
                if response.status_code == 200:
                    data = response.json()
                    items = data.get('items', [])
                    
                    print(f"📄 Página {page}: {len(items)} usuários em {elapsed:.3f}s")
                    
                    if items:
                        first_user = items[0]
                        last_user = items[-1]
                        print(f"   👥 IDs: {first_user['id']} → {last_user['id']}")
                        
                else:
                    print(f"❌ Página {page}: Status {response.status_code}")
                    
            except Exception as e:
                print(f"❌ Página {page}: Erro {e}")

if __name__ == "__main__":
    print("🧪 Script de Teste de Performance")
    print("Certifique-se de que o servidor FastAPI está rodando em localhost:8000")
    print()
    
    try:
        asyncio.run(test_endpoint_performance())
        asyncio.run(test_pagination_sequence())
        
        print("\n✅ Testes concluídos!")
        print("\n💡 Dicas para usar o endpoint otimizado:")
        print("   • Use include_posts=false para listagens rápidas")
        print("   • Use include_likes=false se não precisar dos likes")
        print("   • Ajuste posts_limit e likes_limit conforme necessário")
        print("   • Use paginação para navegar por grandes volumes")
        
    except KeyboardInterrupt:
        print("\n⏹️  Teste interrompido pelo usuário")
    except Exception as e:
        print(f"\n❌ Erro geral: {e}")
