from pyngrok import ngrok
import subprocess
import sys

print("Iniciando tunel ngrok para o servidor Grupo Band...")
print("Aguarde...")

try:
    # Abre o tunel para a porta 8000
    tunnel = ngrok.connect(8000, "http")
    public_url = tunnel.public_url
    https_url = public_url.replace("http://", "https://")
    
    print("\n" + "="*50)
    print("TUNEL ATIVO! Acesse no celular:")
    print(f"\n  {https_url}\n")
    print("="*50)
    print("\nEsse endereco funciona em QUALQUER rede (4G, WiFi, etc)")
    print("Pressione Ctrl+C para encerrar\n")
    
    # Mantém rodando
    input("Pressione Enter para encerrar o tunel...")
    
except Exception as e:
    print(f"Erro: {e}")
    print("Verifique se o servidor esta rodando em localhost:8000")
