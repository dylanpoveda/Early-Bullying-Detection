import asyncio
from config import Config
from alert_system import AlertSystem

async def test_telegram():
    """Prueba la conexión con Telegram"""
    config = Config()
    
    print("Probando conexión con Telegram...")
    print(f"Token configurado: {'Sí' if config.telegram_token else 'No'}")
    print(f"Chat ID configurado: {'Sí' if config.telegram_chat_id else 'No'}")
    
    if not config.telegram_token or config.telegram_token == "TU_TOKEN_AQUI":
        print("❌ Token no configurado. Edita config.yaml")
        return
    
    if not config.telegram_chat_id or config.telegram_chat_id == "TU_CHAT_ID_AQUI":
        print("❌ Chat ID no configurado. Edita config.yaml")
        return
    
    alert_system = AlertSystem(config)
    
    if await alert_system.test_connection():
        print("✅ ¡Conexión exitosa! El bot está funcionando")
    else:
        print("❌ Error de conexión. Verifica token y chat ID")

if __name__ == "__main__":
    asyncio.run(test_telegram())