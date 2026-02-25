import asyncio
from config import Config
from alert_system import AlertSystem

async def test_telegram():
    """Prueba la conexión con Telegram"""
    config = Config()
    
    print("Probando conexion con Telegram...")
    print(f"Token configurado: {'Si' if config.telegram_token else 'No'}")
    print(f"Chat ID configurado: {'Si' if config.telegram_chat_id else 'No'}")
    
    if not config.telegram_token or config.telegram_token == "TU_TOKEN_AQUI":
        print("ERROR: Token no configurado. Edita config.yaml")
        return
    
    if not config.telegram_chat_id or config.telegram_chat_id == "TU_CHAT_ID_AQUI":
        print("ERROR: Chat ID no configurado. Edita config.yaml")
        return
    
    alert_system = AlertSystem(config)
    
    if await alert_system.test_connection():
        print("EXITO: Conexion exitosa! El bot esta funcionando")
    else:
        print("ERROR: Error de conexion. Verifica token y chat ID")

if __name__ == "__main__":
    asyncio.run(test_telegram())