import asyncio
import json
from telegram import Bot
from config import Config

class TelegramGroupSetup:
    def __init__(self):
        self.config = Config()
        self.bot = None
        
        if self.config.telegram_token:
            self.bot = Bot(token=self.config.telegram_token)
    
    async def get_chat_info(self):
        """Obtiene información del chat/grupo actual"""
        
        if not self.bot:
            print("❌ Token de Telegram no configurado")
            return
        
        try:
            # Obtener actualizaciones recientes
            updates = await self.bot.get_updates(limit=10)
            
            if not updates:
                print("⚠️ No hay mensajes recientes. Envía un mensaje al bot o grupo primero.")
                return
            
            print("="*60)
            print("CHATS DISPONIBLES")
            print("="*60)
            
            chats_found = {}
            
            for update in updates:
                if update.message:
                    chat = update.message.chat
                    chat_id = chat.id
                    
                    if chat_id not in chats_found:
                        chat_type = chat.type
                        chat_title = chat.title if chat.title else f"{chat.first_name or ''} {chat.last_name or ''}".strip()
                        
                        chats_found[chat_id] = {
                            'type': chat_type,
                            'title': chat_title,
                            'username': chat.username
                        }
            
            # Mostrar chats encontrados
            for chat_id, info in chats_found.items():
                chat_type_emoji = {
                    'private': '👤',
                    'group': '👥',
                    'supergroup': '👥',
                    'channel': '📢'
                }.get(info['type'], '❓')
                
                print(f"{chat_type_emoji} {info['type'].upper()}: {info['title']}")
                print(f"   Chat ID: {chat_id}")
                if info['username']:
                    print(f"   Username: @{info['username']}")
                print()
            
            return chats_found
            
        except Exception as e:
            print(f"❌ Error obteniendo información: {e}")
    
    async def test_group_access(self, chat_id):
        """Prueba si el bot puede enviar mensajes al grupo"""
        
        try:
            # Obtener información del chat
            chat = await self.bot.get_chat(chat_id)
            
            print(f"✅ Acceso al chat: {chat.title or 'Chat privado'}")
            print(f"   Tipo: {chat.type}")
            print(f"   Miembros: {chat.get_member_count() if hasattr(chat, 'get_member_count') else 'N/A'}")
            
            # Enviar mensaje de prueba
            test_message = "🤖 Bot de detección de bullying conectado correctamente al grupo"
            await self.bot.send_message(chat_id=chat_id, text=test_message)
            
            print("✅ Mensaje de prueba enviado correctamente")
            return True
            
        except Exception as e:
            print(f"❌ Error accediendo al grupo: {e}")
            return False
    
    async def setup_group_config(self):
        """Configuración interactiva para grupos"""
        
        print("="*60)
        print("CONFIGURACIÓN DE GRUPO DE TELEGRAM")
        print("="*60)
        
        if not self.bot:
            print("❌ Configura primero el token en config.yaml")
            return
        
        print("\n1. Obteniendo chats disponibles...")
        chats = await self.get_chat_info()
        
        if not chats:
            print("\n📱 PASOS PARA CONFIGURAR:")
            print("1. Agrega tu bot al grupo de Telegram")
            print("2. Hazlo administrador con permisos de enviar mensajes")
            print("3. Envía un mensaje en el grupo (ej: /start)")
            print("4. Ejecuta este script nuevamente")
            return
        
        print("\n2. Selecciona el chat de destino:")
        chat_list = list(chats.items())
        
        for i, (chat_id, info) in enumerate(chat_list, 1):
            emoji = '👥' if info['type'] in ['group', 'supergroup'] else '👤'
            print(f"   {i}. {emoji} {info['title']} (ID: {chat_id})")
        
        try:
            choice = int(input(f"\nElige opción (1-{len(chat_list)}): ")) - 1
            selected_chat_id, selected_info = chat_list[choice]
            
            print(f"\n3. Probando acceso a: {selected_info['title']}")
            
            if await self.test_group_access(selected_chat_id):
                # Actualizar configuración
                await self.update_config(selected_chat_id, selected_info)
            
        except (ValueError, IndexError):
            print("❌ Opción inválida")
    
    async def update_config(self, chat_id, chat_info):
        """Actualiza config.yaml con el nuevo chat ID"""
        
        print(f"\n4. Actualizando configuración...")
        
        # Leer configuración actual
        import yaml
        
        try:
            with open('config.yaml', 'r', encoding='utf-8') as f:
                config_data = yaml.safe_load(f)
            
            # Actualizar chat ID
            if 'alerts' not in config_data:
                config_data['alerts'] = {}
            
            config_data['alerts']['telegram_chat_id'] = str(chat_id)
            
            # Guardar configuración
            with open('config.yaml', 'w', encoding='utf-8') as f:
                yaml.dump(config_data, f, default_flow_style=False, allow_unicode=True)
            
            print("✅ Configuración actualizada en config.yaml")
            print(f"   Chat ID: {chat_id}")
            print(f"   Nombre: {chat_info['title']}")
            print(f"   Tipo: {chat_info['type']}")
            
            # Enviar mensaje de confirmación
            confirmation_msg = f"""🎯 CONFIGURACIÓN COMPLETADA

✅ Bot configurado para grupo: {chat_info['title']}
🆔 Chat ID: {chat_id}
🤖 El sistema enviará alertas de bullying a este grupo

Para probar el sistema:
• Ejecuta: python main.py (cámara en tiempo real)
• O ejecuta: python main_video.py (análisis de video)"""

            await self.bot.send_message(chat_id=chat_id, text=confirmation_msg)
            
        except Exception as e:
            print(f"❌ Error actualizando configuración: {e}")

async def main():
    """Función principal"""
    
    setup = TelegramGroupSetup()
    await setup.setup_group_config()

if __name__ == "__main__":
    asyncio.run(main())