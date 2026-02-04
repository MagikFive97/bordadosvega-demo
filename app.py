import streamlit as st
import json
import os
import pandas as pd
from datetime import datetime
from PIL import Image
# import plotly.express as px

# ========== CONFIGURACIÓN ==========
st.set_page_config(
    page_title="BordadosVega - Demo",
    page_icon="🧵",
    layout="wide"
)

# ========== CARGAR DATOS ==========
@st.cache_data
def cargar_datos():
    with open('data/pueblos.json', 'r', encoding='utf-8') as f:
        pueblos = json.load(f)
    with open('data/precios.json', 'r', encoding='utf-8') as f:
        precios = json.load(f)
    return pueblos, precios

pueblos, precios = cargar_datos()

# ========== CSS PERSONALIZADO ==========
st.markdown("""
<style>
    /* Estilo WhatsApp */
    .whatsapp-message {
        padding: 10px 15px;
        border-radius: 18px;
        margin: 5px 0;
        max-width: 70%;
        word-wrap: break-word;
    }
    .message-cliente {
        background-color: #dcf8c6;
        margin-left: auto;
        margin-right: 0;
    }
    .message-vega {
        background-color: #ffffff;
        border: 1px solid #e0e0e0;
        margin-right: auto;
    }
    /* Botones estilo WhatsApp */
    .stButton > button {
        border-radius: 20px;
        border: 1px solid #25D366;
        color: #25D366;
        background: white;
        padding: 10px 20px;
        margin: 5px;
    }
    .stButton > button:hover {
        background: #25D366;
        color: white;
    }
</style>
""", unsafe_allow_html=True)

# ========== FUNCIONES PRINCIPALES ==========
def calcular_presupuesto(cantidad, producto, tipo_bordado=None):
    """Calcula presupuesto automático"""
    if producto == "camiseta":
        precio_unitario = 14.90
    elif producto == "sudaderas":
        precio_unitario = 29.90
    else:
        precio_unitario = 14.90
    
    total = precio_unitario * cantidad
    
    if tipo_bordado:
        if tipo_bordado == "pequeño":
            total += 3.50 * cantidad
        elif tipo_bordado == "mediano":
            total += 5.90 * cantidad
        elif tipo_bordado == "grande":
            total += 8.90 * cantidad
    
    if cantidad >= 10:
        total *= 0.88  # 12% descuento
    
    return round(total, 2)

def info_envio(pueblo):
    """Obtiene información de envío para un pueblo"""
    if pueblo in pueblos:
        info = pueblos[pueblo]
        return f"""
        🚚 **Envío a {pueblo}:**
        • Estándar ({info['estándar']}): {info['costo']}
        • Urgente ({info['urgente']}): 14,90€
        
        💡 {info['recomendación']}
        """
    else:
        return f"""
        📦 **Para {pueblo}:**
        • Envío nacional: 8,90€ (5-7 días)
        • Urgente: 19,90€ (2-3 días)
        
        ¿Me confirmas la dirección exacta para calcular mejor?
        """

def mostrar_colores(tipo_prenda):
    """Muestra imágenes de colores disponibles"""
    colores_dir = "images/colores"
    if os.path.exists(colores_dir):
        archivos = os.listdir(colores_dir)
        if archivos:
            cols = st.columns(3)
            for idx, archivo in enumerate(archivos[:6]):
                with cols[idx % 3]:
                    ruta = os.path.join(colores_dir, archivo)
                    try:
                        img = Image.open(ruta)
                        st.image(img, caption=archivo.replace('.jpg', ''), width=150)
                    except:
                        st.write(f"🎨 {archivo.replace('.jpg', '')}")
    else:
        st.info("📸 *Aquí aparecerían las fotos de los colores disponibles*")

# ========== PANEL DE CONTROL ==========
def panel_control():
    st.sidebar.title("📊 Panel de Control")
    
    # Métricas simuladas
    st.sidebar.metric("Consultas hoy", "47")
    st.sidebar.metric("Tiempo respuesta", "1.8s")
    st.sidebar.metric("Leads capturados", "12")
    
    # Alertas activas
    st.sidebar.subheader("🚨 Alertas Activas")
    
    alertas = [
        {"tipo": "⚠️", "cliente": "Restaurante El Buen Comer", "presupuesto": "450€", "estado": "Sin contacto"},
        {"tipo": "📦", "cliente": "Gimnasio Almoradí Fit", "presupuesto": "890€", "estado": "En negociación"},
        {"tipo": "🧵", "cliente": "María Gómez", "presupuesto": "120€", "estado": "Logo por revisar"}
    ]
    
    for alerta in alertas:
        with st.sidebar.expander(f"{alerta['tipo']} {alerta['cliente']}"):
            st.write(f"**Presupuesto:** {alerta['presupuesto']}")
            st.write(f"**Estado:** {alerta['estado']}")
            if st.button(f"Contactar {alerta['cliente'].split()[-1]}", key=alerta['cliente']):
                st.session_state['chat_input'] = f"Hola {alerta['cliente']}, soy Vega..."
                st.rerun()

# ========== CHAT PRINCIPAL ==========
def chat_principal():
    st.title("🧵 BordadosVega - Demo Asistente IA")
    
    # Inicializar historial de chat
    if 'mensajes' not in st.session_state:
        st.session_state.mensajes = [
            {"rol": "vega", "texto": "¡Hola! Soy Vega, tu asistente de BordadosVega. ¿En qué puedo ayudarte hoy?"}
        ]
    
    # Mostrar historial de mensajes
    chat_container = st.container()
    with chat_container:
        for msg in st.session_state.mensajes:
            clase = "message-vega" if msg["rol"] == "vega" else "message-cliente"
            alineacion = "left" if msg["rol"] == "vega" else "right"
            
            st.markdown(f"""
            <div style="text-align: {alineacion};">
                <div class="whatsapp-message {clase}" style="display: inline-block;">
                    {msg['texto']}
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    # Botones rápidos
    st.subheader("📱 Botones rápidos")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("📦 Precios camisetas"):
            respuesta = f"""
            👕 **Precios camisetas:**
            • Básica (algodón): {precios['camisetas']['básica']}
            • Premium (calidad): {precios['camisetas']['premium']}
            • Técnica (dry-fit): {precios['camisetas']['técnica']}
            
            📦 **Packs empresa (10+ unidades):** 12% descuento
            """
            st.session_state.mensajes.append({"rol": "cliente", "texto": "¿Precios de camisetas?"})
            st.session_state.mensajes.append({"rol": "vega", "texto": respuesta})
            st.rerun()
    
    with col2:
        if st.button("🏢 Packs empresas"):
            respuesta = """
            🏢 **Packs para empresas:**
            
            1. **Pack Básico:**
               • 10 camisetas + bordado pequeño
               • Precio total: ~180€
               
            2. **Pack Completo:**
               • 20 camisetas + 10 sudaderas
               • Bordado mediano incluido
               • Precio total: ~890€
               
            3. **Pack Premium:**
               • Todo personalizado
               • Diseño exclusivo
               • Entrega programada
            
            ¿Para cuántas personas sería?
            """
            st.session_state.mensajes.append({"rol": "cliente", "texto": "¿Packs para empresas?"})
            st.session_state.mensajes.append({"rol": "vega", "texto": respuesta})
            st.rerun()
    
    with col3:
        if st.button("🧵 Bordado logo"):
            respuesta = f"""
            🧵 **Precios bordado:**
            • Pequeño (hasta 8cm): {precios['bordados']['pequeño']} por prenda
            • Mediano (8-15cm): {precios['bordados']['mediano']} por prenda
            • Grande (15-25cm): {precios['bordados']['grande']} por prenda
            
            💰 **Gastos preparación:** 25€ (una sola vez)
            
            📤 ¿Tienes el logo listo? Puedo evaluar su calidad.
            """
            st.session_state.mensajes.append({"rol": "cliente", "texto": "¿Precios de bordado?"})
            st.session_state.mensajes.append({"rol": "vega", "texto": respuesta})
            st.rerun()
    
    with col4:
        if st.button("👨‍💼 Hablar con humano"):
            respuesta = """
            👨‍💼 **Perfecto, te paso con Carlos:**
            
            🚨 **ALERTA ENVIADA AL EQUIPO:**
            • Cliente solicita atención personal
            • Presupuesto estimado: En proceso
            • Urgencia: MEDIA
            
            📞 Carlos te contactará en menos de 5 minutos.
            
            Mientras, ¿quieres que te prepare alguna información?
            """
            st.session_state.mensajes.append({"rol": "cliente", "texto": "Quiero hablar con humano"})
            st.session_state.mensajes.append({"rol": "vega", "texto": respuesta})
            st.rerun()
    
    # Input de chat
    st.subheader("💬 Escribe tu mensaje")
    
    # Crear columnas para el input
    col_input, col_enviar = st.columns([4, 1])
    
    with col_input:
        user_input = st.text_input(
            "Escribe como si fueras cliente...",
            key="chat_input",
            label_visibility="collapsed",
            placeholder="Ej: ¿Precio de 20 camisetas con bordado?"
        )
    
    with col_enviar:
        enviar = st.button("Enviar ➤", use_container_width=True)
    
    # Procesar mensaje
    if enviar and user_input:
        # Agregar mensaje del cliente
        st.session_state.mensajes.append({"rol": "cliente", "texto": user_input})
        
        # Respuesta automática basada en palabras clave
        respuesta = generar_respuesta(user_input.lower())
        
        # Agregar respuesta del asistente
        st.session_state.mensajes.append({"rol": "vega", "texto": respuesta})
        
        # Limpiar input
        st.session_state.chat_input = ""
        st.rerun()

def generar_respuesta(mensaje):
    """Genera respuesta automática basada en palabras clave"""
    
    # Detectar envíos
    if any(palabra in mensaje for palabra in ["envío", "envio", "entrega", "llega", "duras", "tarda"]):
        for pueblo in pueblos.keys():
            if pueblo.lower() in mensaje:
                return info_envio(pueblo)
        return info_envio("Desconocido")
    
    # Detectar colores
    if any(palabra in mensaje for palabra in ["color", "colores", "foto", "imagen", "muestra"]):
        st.info("📸 Mostrando colores disponibles...")
        mostrar_colores("camiseta")
        return "Aquí tienes nuestra paleta de colores. ¿Buscas algún tono en particular?"
    
    # Detectar logo/pixelado
    if any(palabra in mensaje for palabra in ["logo", "pixelado", "calidad", "mejorar", "imagen"]):
        return """
        🔍 **Análisis de logos:**
        
        Si tu logo está pixelado:
        1. **Servicio vectorización:** 15€
        2. **Resultado:** Logo nítido para cualquier tamaño
        3. **Tiempo:** 24-48 horas
        
        📤 Puedes enviarme la imagen para evaluarla.
        
        ¿Te interesa el servicio de vectorización?
        """
    
    # Detectar presupuesto
    if any(palabra in mensaje for palabra in ["presupuesto", "precio", "cuanto", "vale", "cuesta"]):
        if "20" in mensaje or "veinte" in mensaje:
            total = calcular_presupuesto(20, "camiseta", "mediano")
            return f"""
            💰 **Presupuesto para 20 camisetas con bordado mediano:**
            
            • 20 camisetas premium: 370€
            • 20 bordados medianos: 118€
            • Descuento pack (12%): -58,56€
            
            **TOTAL APROXIMADO: {total}€** (IVA incluido)
            
            ¿Te parece bien? ¿Necesitas algún ajuste?
            """
    
    # Respuesta por defecto
    return """
    ¡Entendido! Para darte la mejor respuesta:
    
    📌 **Puedo ayudarte con:**
    1. Precios y presupuestos
    2. Información de envíos
    3. Packs para empresas
    4. Calidad de logos
    5. Plazos de entrega
    
    ¿Qué necesitas exactamente? También puedes usar los botones de arriba.
    """

# ========== EJECUCIÓN PRINCIPAL ==========
def main():
    # Panel de control en sidebar
    panel_control()
    
    # Chat principal
    chat_principal()
    
    # Información de demostración
    with st.expander("ℹ️ Cómo funciona este demo"):
        st.write("""
        **Este es un prototipo funcional que muestra:**
        1. ✅ Respuestas automáticas a preguntas frecuentes
        2. ✅ Cálculo de presupuestos instantáneos
        3. ✅ Derivación inteligente a equipo humano
        4. ✅ Panel de control para el equipo
        
        **Para implementación real necesitaríamos:**
        1. WhatsApp Business API
        2. Base de datos real de productos
        3. Integración con sistema de pedidos
        4. Entrenamiento con datos reales de la empresa
        """)

if __name__ == "__main__":
    main()