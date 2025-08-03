#!/usr/bin/env python3
"""
Script de teste de performance para verificar a otimização do endpoint
"""

import asyncio
import time
import httpx
import json

async def test_performance_optimization():
    """Testa a performance do endpoint otimizado sem limitação de likes"""
    
    base_url = "http://localhost:8000"
    
    print("🚀 Testando Performance do Endpoint Otimizado")
    print("=" * 60)
    
    # Configurações de teste progressivo
    test_scenarios = [
        {
            "name": "Teste Rápido - 5 usuários, 3 posts cada",
            "params": {
                "page": 1,
                "per_page": 5,
                "include_posts": True,
                "include_likes": True,
                "posts_limit": 3,
                "likes_limit": 5
            }
        },
        {
            "name": "Teste Médio - 10 usuários, 10 posts cada",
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
            "name": "Teste Intenso - 20 usuários, 20 posts cada",
            "params": {
                "page": 1,
                "per_page": 20,
                "include_posts": True,
                "include_likes": True,
                "posts_limit": 20,
                "likes_limit": 15
            }
        },
        {
            "name": "Teste de Paginação - Página no meio (página 100)",
            "params": {
                "page": 100,
                "per_page": 15,
                "include_posts": True,
                "include_likes": True,
                "posts_limit": 15,
                "likes_limit": 10
            }
        },
        {
            "name": "Teste Extremo - 50 usuários com máximo de posts",
            "params": {
                "page": 1,
                "per_page": 50,
                "include_posts": True,
                "include_likes": True,
                "posts_limit": 20,
                "likes_limit": 20
            }
        }
    ]
    
    async with httpx.AsyncClient() as client:
        for i, scenario in enumerate(test_scenarios, 1):
            print(f"\n📊 {i}/5 - {scenario['name']}")
            print("-" * 50)
            
            try:
                # Executar teste 3 vezes para média
                times = []
                
                for run in range(3):
                    start_time = time.time()
                    
                    response = await client.get(
                        f"{base_url}/users/with-relationships",
                        params=scenario['params'],
                        timeout=30.0
                    )
                    
                    end_time = time.time()
                    elapsed = end_time - start_time
                    times.append(elapsed)
                    
                    if run == 0:  # Só mostrar detalhes na primeira execução
                        if response.status_code == 200:
                            data = response.json()
                            
                            print(f"✅ Status: {response.status_code}")
                            print(f"👥 Usuários retornados: {len(data.get('items', []))}")
                            print(f"📄 Página: {data.get('page', 'N/A')}/{data.get('pages', 'N/A')}")
                            print(f"📊 Total de usuários no BD: {data.get('total', 'N/A'):,}")
                            
                            # Contar total de posts e likes retornados
                            total_posts = sum(len(user.get('posts', [])) for user in data.get('items', []))
                            total_likes = sum(len(user.get('likes_given', [])) for user in data.get('items', []))
                            
                            print(f"📝 Total de posts retornados: {total_posts}")
                            print(f"❤️  Total de likes retornados: {total_likes}")
                            
                            if data.get('items'):
                                first_user = data['items'][0]
                                print(f"👤 Primeiro usuário: {first_user.get('username', 'N/A')}")
                                print(f"   📝 Posts: {len(first_user.get('posts', []))}")
                                print(f"   ❤️  Likes dados: {len(first_user.get('likes_given', []))}")
                                print(f"   📊 Total posts: {first_user.get('total_posts', 0):,}")
                                print(f"   📊 Total likes recebidos: {first_user.get('total_likes_received', 0):,}")
                                print(f"   📊 Total likes dados: {first_user.get('total_likes_given', 0):,}")
                        else:
                            print(f"❌ Status: {response.status_code}")
                            print(f"📄 Erro: {response.text[:200]}")
                
                # Calcular estatísticas de tempo
                avg_time = sum(times) / len(times)
                min_time = min(times)
                max_time = max(times)
                
                print(f"⏱️  Tempo médio: {avg_time:.3f}s")
                print(f"⏱️  Tempo mínimo: {min_time:.3f}s")
                print(f"⏱️  Tempo máximo: {max_time:.3f}s")
                
                # Avaliar performance
                if avg_time < 0.5:
                    print("🚀 Performance: EXCELENTE")
                elif avg_time < 1.0:
                    print("✅ Performance: BOA")
                elif avg_time < 2.0:
                    print("⚠️  Performance: ACEITÁVEL")
                else:
                    print("🐌 Performance: LENTA")
                    
            except httpx.TimeoutException:
                print(f"⏰ TIMEOUT após 30 segundos")
            except Exception as e:
                print(f"❌ Erro: {e}")
    
    print(f"\n{'='*60}")
    print("🏁 Teste de Performance Concluído!")
    print("\n💡 Interpretação dos Resultados:")
    print("   🚀 < 0.5s = Excelente para produção")
    print("   ✅ < 1.0s = Boa performance")
    print("   ⚠️  < 2.0s = Aceitável, considere otimizações")
    print("   🐌 > 2.0s = Lenta, necessita otimização")

async def test_comparison_modes():
    """Compara diferentes modos do endpoint"""
    
    print("\n🔄 Testando Diferentes Modos de Operação")
    print("=" * 50)
    
    base_url = "http://localhost:8000"
    
    modes = [
        {
            "name": "Apenas usuários (sem relacionamentos)",
            "params": {
                "page": 1,
                "per_page": 20,
                "include_posts": False,
                "include_likes": False
            }
        },
        {
            "name": "Usuários + Posts (sem likes)",
            "params": {
                "page": 1,
                "per_page": 20,
                "include_posts": True,
                "include_likes": False,
                "posts_limit": 10
            }
        },
        {
            "name": "Usuários + Likes (sem posts)",
            "params": {
                "page": 1,
                "per_page": 20,
                "include_posts": False,
                "include_likes": True,
                "likes_limit": 10
            }
        },
        {
            "name": "Completo (usuários + posts + likes)",
            "params": {
                "page": 1,
                "per_page": 20,
                "include_posts": True,
                "include_likes": True,
                "posts_limit": 10,
                "likes_limit": 10
            }
        }
    ]
    
    async with httpx.AsyncClient() as client:
        for mode in modes:
            print(f"\n📊 {mode['name']}")
            print("-" * 30)
            
            try:
                start_time = time.time()
                
                response = await client.get(
                    f"{base_url}/users/with-relationships",
                    params=mode['params'],
                    timeout=15.0
                )
                
                end_time = time.time()
                elapsed = end_time - start_time
                
                if response.status_code == 200:
                    data = response.json()
                    print(f"✅ Tempo: {elapsed:.3f}s")
                    print(f"📦 Tamanho resposta: ~{len(response.content):,} bytes")
                    print(f"👥 Usuários: {len(data.get('items', []))}")
                else:
                    print(f"❌ Erro: {response.status_code}")
                    
            except Exception as e:
                print(f"❌ Erro: {e}")

if __name__ == "__main__":
    print("🧪 Teste de Performance - Endpoint Otimizado")
    print("Certifique-se de que o servidor está rodando em localhost:8000")
    print()
    
    try:
        asyncio.run(test_performance_optimization())
        asyncio.run(test_comparison_modes())
        
    except KeyboardInterrupt:
        print("\n⏹️  Teste interrompido pelo usuário")
    except Exception as e:
        print(f"\n❌ Erro geral: {e}")
