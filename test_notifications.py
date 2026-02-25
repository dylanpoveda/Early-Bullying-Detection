import asyncio
from config import Config
from alert_system import AlertSystem

async def test_telegram():
    """Prueba la conexión con Telegram"""
    
    print("="*60)
    print("DIAGNÓSTICO DE NOTIFICACIONES")
    print("="*60)
    
    # Cargar configuración
    config = Config()
    
    print("\n1. CONFIGURACIÓN:")
    print(f"   Token: {config.telegram_token[:20]}..." if config.telegram_token else "   Token: NO CONFIGURADO")
    print(f"   Chat ID: {config.telegram_chat_id}")
    print(f"   Umbral violencia: {config.violence_threshold}")
    print(f"   Min detecciones: {config.min_consecutive_detections}")
    print(f"   Ventana detección: {config.detection_window}")
    
    # Probar Telegram
    print("\n2. PROBANDO TELEGRAM:")
    alert_system = AlertSystem(config)
    
    if not alert_system.bot:
        print("   ❌ Bot de Telegram NO inicializado")
        print("   Verifica token en config.yaml")
        return
    
    print("   ✅ Bot inicializado")
    
    # Enviar mensaje de prueba
    print("\n3. ENVIANDO MENSAJE DE PRUEBA:")
    try:
        success = await alert_system.test_connection()
        if success:
            print("   ✅ Mensaje enviado correctamente")
        else:
            print("   ❌ Error enviando mensaje")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Simular alerta de bullying
    print("\n4. SIMULANDO ALERTA DE BULLYING:")
    fake_results = {
        'violence_detected': True,
        'confidence': 0.95,
        'people_count': 2,
        'weapons': [],
        'detection_ratio': '10/10',
        'bullying_count': 10
    }
    
    try:
        await alert_system.send_alert(fake_results, None)
        print("   ✅ Alerta simulada enviada")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    print("\n" + "="*60)
    print("DIAGNÓSTICO COMPLETADO")
    print("="*60)

if __name__ == "__main__":
    asyncio.run(test_telegram())
