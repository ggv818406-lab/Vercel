from flask import Flask, request, send_from_directory
import requests
from datetime import datetime

app = Flask(__name__, static_folder="static")

# 🔹 Coloque seu webhook aqui
WEBHOOK_URL = "https://discord.com/api/webhooks/1429771453334552628/R4uhx7WslGil8sKKzEI_oxDpa5jHe_lc7iXZSY0KnZpj8lkS-Z_3K__KX7GMnGRVQohm"

def get_ip_info():
    """Obtém informações do IP usando ipinfo.io"""
    try:
        response = requests.get("https://ipinfo.io/json", timeout=10)
        data = response.json()
        
        # Processar coordenadas
        coords = "Desconhecida"
        if data.get("loc"):
            lat, lon = data["loc"].split(",")
            coords = f"{lat}, {lon}"
        
        return {
            "ip": data.get("ip", "Desconhecido"),
            "city": data.get("city", "Desconhecida"),
            "region": data.get("region", "Desconhecida"),
            "country": data.get("country", "Desconhecido"),
            "coordinates": coords,
            "org": data.get("org", "Desconhecido"),
            "timezone": data.get("timezone", "Desconhecido"),
            "asn": data.get("org", "Desconhecido").split()[0] if data.get("org") else "Desconhecido"
        }
    except Exception as e:
        return None

def detect_browser(user_agent):
    """Detecta navegador baseado no User Agent"""
    ua = user_agent.lower()
    
    if "chrome" in ua and "edg" not in ua:
        return "Google Chrome"
    elif "firefox" in ua:
        return "Mozilla Firefox"
    elif "safari" in ua and "chrome" not in ua:
        return "Apple Safari"
    elif "edg" in ua:
        return "Microsoft Edge"
    elif "opera" in ua:
        return "Opera"
    elif "brave" in ua:
        return "Brave"
    else:
        return "Unknown Browser"

def detect_os(user_agent):
    """Detecta sistema operacional baseado no User Agent"""
    ua = user_agent.lower()
    
    if "windows" in ua:
        return "Windows"
    elif "mac" in ua:
        return "macOS"
    elif "linux" in ua:
        return "Linux"
    elif "android" in ua:
        return "Android"
    elif "iphone" in ua or "ipad" in ua:
        return "iOS"
    else:
        return "Unknown OS"

def detect_security_info(ip_info):
    """Detecta informações de segurança"""
    org = ip_info.get("org", "").lower() if ip_info else ""
    
    vpn_indicators = ['vpn', 'proxy', 'tor', 'anonymous']
    hosting_indicators = ['digitalocean', 'aws', 'google cloud', 'azure', 'linode', 'vultr', 'ovh']
    
    is_vpn = any(indicator in org for indicator in vpn_indicators)
    is_hosting = any(indicator in org for indicator in hosting_indicators)
    
    return {
        "vpn": is_vpn,
        "hosting": is_hosting,
        "mobile": False,
        "bot": False
    }

@app.route("/")
def index():
    # Enviar webhook automaticamente quando a página principal for acessada
    send_webhook_automatically(request)
    return send_from_directory("static", "index.html")

@app.route("/image.jpg")
def image():
    return send_from_directory("static", "image.jpg")

def send_webhook_automatically(request):
    """Função para enviar webhook automaticamente"""
    user_agent = request.headers.get("User-Agent", "Desconhecido")
    timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
    
    # Obter informações do IP
    ip_info = get_ip_info()
    
    # Detectar navegador e OS
    browser = detect_browser(user_agent)
    os_name = detect_os(user_agent)
    
    # Detectar se é bot
    is_bot = any(bot in user_agent.lower() for bot in ['bot', 'crawler', 'spider', 'vercel'])
    
    # Informações de segurança
    security_info = detect_security_info(ip_info)
    security_info["bot"] = is_bot

    # Construir mensagem para Discord
    message = "**📱 NOVO DISPOSITIVO CLICOU NA FOTO**\n\n"
    
    message += "**🌐 IP Info:**\n"
    if ip_info:
        message += f"> **IP:** `{ip_info['ip']}`\n"
        message += f"> **Provider:** `{ip_info['org']}`\n"
        message += f"> **País:** `{ip_info['country']}`\n"
        message += f"> **Cidade:** `{ip_info['city']}`\n"
        message += f"> **Coordenadas:** `{ip_info['coordinates']}`\n"
        message += f"> **VPN:** `{security_info['vpn']}`\n"
        message += f"> **Bot:** `{security_info['bot']}`\n\n"
    else:
        message += f"> **IP:** `Desconhecido`\n"
        message += f"> **Provider:** `Desconhecido`\n"
        message += f"> **País:** `Desconhecido`\n"
        message += f"> **Cidade:** `Desconhecido`\n"
        message += f"> **Coordenadas:** `Desconhecida`\n"
        message += f"> **VPN:** `False`\n"
        message += f"> **Bot:** `{security_info['bot']}`\n\n"
    
    message += "**💻 PC Info:**\n"
    message += f"> **Sistema:** `{os_name}`\n"
    message += f"> **Navegador:** `{browser}`\n\n"
    
    message += f"**🕒 Horário:** `{timestamp}`"

    payload = {
        "content": message
    }

    try:
        requests.post(WEBHOOK_URL, json=payload, timeout=10)
    except Exception as e:
        print("Erro ao enviar webhook:", e)

if __name__ == "__main__":
    app.run()