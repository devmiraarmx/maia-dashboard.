# MAIA - Mercado Libre Analytics AI Dashboard

Dashboard inteligente con chatbot Claude para análisis de productos de Mercado Libre de Anforama.

## 📋 Descripción del Proyecto

MAIA es una aplicación web Flask que conecta con Google Sheets y Claude API para proporcionar análisis inteligente de inventario de Mercado Libre. Incluye:

- 📊 Dashboard de inventario con métricas clave
- 💬 Chatbot IA (Claude) para consultas en lenguaje natural
- 📈 Insights automáticos
- 🎨 UI/UX moderno con sidebar colapsable

## 🏗️ Estructura del Proyecto

```
maia-dashboard/
├── app.py                    # Backend Flask + integración Claude API
├── templates/
│   └── index.html           # Frontend con diseño aprobado
├── static/
│   ├── css/
│   │   └── style.css       # Estilos personalizados (si necesarios)
│   └── js/
│       └── main.js         # JavaScript interactivo
├── requirements.txt         # Dependencias Python
├── .env                     # Variables de entorno (NO SUBIR A GIT)
├── .gitignore              # Ignorar archivos sensibles
└── README.md               # Este archivo
```

## 🔧 Configuración e Instalación

### 1. Crear el entorno virtual

```bash
python -m venv venv
```

### 2. Activar el entorno virtual

**Windows:**
```bash
venv\Scripts\activate
```

**Mac/Linux:**
```bash
source venv/bin/activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno

Crear archivo `.env` en la raíz con:

```env
ANTHROPIC_API_KEY=tu_api_key_aqui
GOOGLE_SHEETS_API_URL=https://script.google.com/macros/s/AKfycbwr9ekj37G6xNNEYLAHf0OmLmsUR5nOmWra0PDIxH3vTNYbOqirRA9785XctynhIvOm/exec
FLASK_SECRET_KEY=supersecretkey123
FLASK_ENV=development
```

### 5. Ejecutar la aplicación

```bash
python app.py
```

La app estará disponible en: `http://localhost:5000`

---

## 📦 Dependencias (requirements.txt)

```
flask==3.0.0
anthropic==0.18.1
requests==2.31.0
python-dotenv==1.0.0
```

---

## 🐍 Backend - app.py

```python
from flask import Flask, render_template, request, jsonify
import anthropic
import requests
import os
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY', 'supersecretkey123')

# Configuración
ANTHROPIC_API_KEY = os.getenv('ANTHROPIC_API_KEY')
GOOGLE_SHEETS_API_URL = os.getenv('GOOGLE_SHEETS_API_URL')

# Cliente de Anthropic
client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

def get_sheets_data(action='all'):
    """Obtener datos de Google Sheets"""
    try:
        params = {'action': action}
        response = requests.get(GOOGLE_SHEETS_API_URL, params=params, timeout=10)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"Error obteniendo datos de Google Sheets: {e}")
        return None

def build_context_for_claude(sheets_data):
    """Construir contexto para Claude con los datos del sheet"""
    
    if not sheets_data:
        return "No hay datos disponibles."
    
    stats = sheets_data.get('stats', {})
    
    context = f"""
Eres MAIA, el asistente de análisis de Mercado Libre para Anforama.

DATOS ACTUALES DEL INVENTARIO:
- Total de productos: {stats.get('total_mlms', 'N/A')}
- Productos con mejor margen en Mercado Libre: {stats.get('mejor_canal_mercadolibre', 'N/A')} ({stats.get('porcentaje_ml', 'N/A')}%)
- Productos con mejor margen en Anforama: {stats.get('mejor_canal_anforama', 'N/A')} ({stats.get('porcentaje_anforama', 'N/A')}%)
- Margen promedio ML: ${stats.get('margen_promedio_ml', 'N/A')}
- Margen promedio Anforama: ${stats.get('margen_promedio_anforama', 'N/A')}
- Costo total de inventario: ${stats.get('costo_total_inventario', 'N/A')}
- Valor total en ML: ${stats.get('valor_total_ml', 'N/A')}

Tienes acceso a datos detallados de cada producto (MLM, título, costos, márgenes, etc.).

INSTRUCCIONES:
- Responde en español de manera clara y concisa
- Si te piden datos específicos de productos, menciona que tienes acceso a toda la información
- Proporciona insights accionables basados en los datos
- Sé profesional pero amigable
- Usa emojis ocasionalmente para hacer las respuestas más amigables
"""
    
    return context

@app.route('/')
def index():
    """Página principal"""
    return render_template('index.html')

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Endpoint para obtener estadísticas"""
    data = get_sheets_data(action='stats')
    if data:
        return jsonify(data)
    return jsonify({'error': 'No se pudieron obtener los datos'}), 500

@app.route('/api/chat', methods=['POST'])
def chat():
    """Endpoint para el chatbot"""
    try:
        user_message = request.json.get('message', '')
        
        if not user_message:
            return jsonify({'error': 'Mensaje vacío'}), 400
        
        # Obtener datos del sheet
        sheets_data = get_sheets_data(action='all')
        context = build_context_for_claude(sheets_data)
        
        # Llamar a Claude API
        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1500,
            temperature=0.7,
            system=context,
            messages=[
                {
                    "role": "user",
                    "content": user_message
                }
            ]
        )
        
        assistant_response = message.content[0].text
        
        return jsonify({
            'response': assistant_response,
            'timestamp': message.id
        })
        
    except Exception as e:
        print(f"Error en chat: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
```

---

## 🎨 Frontend - templates/index.html

```html
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>MAIA - Mercado Libre Analytics AI</title>
    
    <!-- Tailwind CSS CDN -->
    <script src="https://cdn.tailwindcss.com"></script>
    
    <!-- Google Fonts -->
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600;700;800&display=swap" rel="stylesheet">
    
    <!-- Lucide Icons -->
    <script src="https://unpkg.com/lucide@latest"></script>
    
    <style>
        body {
            font-family: 'Outfit', sans-serif;
        }
        
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }
        
        .animate-fadeIn {
            animation: fadeIn 0.3s ease-out;
        }
        
        .custom-scrollbar::-webkit-scrollbar {
            width: 6px;
        }
        
        .custom-scrollbar::-webkit-scrollbar-track {
            background: #f1f5f9;
            border-radius: 10px;
        }
        
        .custom-scrollbar::-webkit-scrollbar-thumb {
            background: #cbd5e1;
            border-radius: 10px;
        }
        
        .custom-scrollbar::-webkit-scrollbar-thumb:hover {
            background: #94a3b8;
        }
    </style>
</head>
<body class="bg-gradient-to-br from-slate-50 via-amber-50/30 to-slate-50">
    <div id="app"></div>
    
    <script>
        // Estado de la aplicación
        let appState = {
            activeSection: 'inventario',
            sidebarCollapsed: false,
            messages: [
                {
                    type: 'assistant',
                    content: '¡Hola Luis! 👋 Soy MAIA, tu asistente de análisis para Mercado Libre. Tengo acceso a tus 1,101 productos. Pregúntame lo que necesites.',
                    timestamp: new Date().toLocaleTimeString('es-MX', { hour: '2-digit', minute: '2-digit' })
                }
            ],
            stats: null,
            loading: false
        };

        // Preguntas rápidas
        const quickQuestions = [
            "¿Cuál es mi producto más rentable?",
            "Muéstrame productos con margen bajo en ML",
            "¿Cuánto cuesta mi inventario total?",
            "Productos con mejor margen en Anforama",
            "Top 10 productos por margen ML",
            "¿Qué productos tienen flete muy alto?",
            "Análisis de márgenes por categoría",
            "Productos donde ML es 20% mejor",
            "Lista de productos con costo > $100",
            "¿Cuál es el margen promedio general?",
            "Productos que deberían subir precio",
            "Comparativa de canales por producto",
            "¿Qué MLMs tienen solo 1 SKU?",
            "Productos con componentes más caros",
            "Estadísticas de descuentos ML",
            "¿Cuántos productos van al rango 149-299?",
            "Productos ideales para enviar a ML",
            "Cálculo de break-even por producto",
            "¿Qué productos tienen imagen rota?",
            "Resumen ejecutivo de mi catálogo"
        ];

        // Cargar estadísticas
        async function loadStats() {
            try {
                const response = await fetch('/api/stats');
                const data = await response.json();
                appState.stats = data;
                renderApp();
            } catch (error) {
                console.error('Error cargando stats:', error);
            }
        }

        // Enviar mensaje al chatbot
        async function sendMessage(message) {
            if (!message.trim()) return;

            // Agregar mensaje del usuario
            appState.messages.push({
                type: 'user',
                content: message,
                timestamp: new Date().toLocaleTimeString('es-MX', { hour: '2-digit', minute: '2-digit' })
            });
            
            appState.loading = true;
            renderApp();

            try {
                const response = await fetch('/api/chat', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ message })
                });

                const data = await response.json();

                // Agregar respuesta del asistente
                appState.messages.push({
                    type: 'assistant',
                    content: data.response,
                    timestamp: new Date().toLocaleTimeString('es-MX', { hour: '2-digit', minute: '2-digit' })
                });
            } catch (error) {
                console.error('Error:', error);
                appState.messages.push({
                    type: 'assistant',
                    content: 'Lo siento, hubo un error al procesar tu mensaje. Por favor intenta de nuevo.',
                    timestamp: new Date().toLocaleTimeString('es-MX', { hour: '2-digit', minute: '2-digit' })
                });
            }

            appState.loading = false;
            renderApp();
        }

        // Renderizar toda la app
        function renderApp() {
            const app = document.getElementById('app');
            
            app.innerHTML = `
                <div class="min-h-screen flex">
                    ${renderSidebar()}
                    <main class="flex-1 overflow-auto">
                        ${renderInsight()}
                        <div class="p-8">
                            ${appState.activeSection === 'inventario' ? renderInventario() : ''}
                            ${appState.activeSection === 'chat' ? renderChat() : ''}
                            ${appState.activeSection === 'ventas' ? renderVentas() : ''}
                        </div>
                    </main>
                </div>
            `;
            
            // Inicializar iconos de Lucide
            lucide.createIcons();
            
            // Scroll al final del chat
            if (appState.activeSection === 'chat') {
                setTimeout(() => {
                    const chatContainer = document.getElementById('chat-messages');
                    if (chatContainer) {
                        chatContainer.scrollTop = chatContainer.scrollHeight;
                    }
                }, 100);
            }
        }

        // Componentes de renderizado
        function renderSidebar() {
            return `
                <aside class="${appState.sidebarCollapsed ? 'w-20' : 'w-64'} bg-gradient-to-b from-slate-800 to-slate-900 border-r border-slate-700 transition-all duration-300 flex flex-col relative">
                    <!-- Logo -->
                    <div class="p-6 border-b border-slate-700">
                        <div class="flex items-center gap-3">
                            <div class="relative">
                                <div class="absolute inset-0 bg-gradient-to-br from-amber-400 to-yellow-500 rounded-xl blur-md opacity-60"></div>
                                <div class="relative bg-gradient-to-br from-amber-400 to-yellow-500 p-2 rounded-xl">
                                    <i data-lucide="sparkles" class="w-6 h-6 text-white"></i>
                                </div>
                            </div>
                            ${!appState.sidebarCollapsed ? `
                                <div>
                                    <h1 class="text-xl font-bold text-white">MAIA</h1>
                                    <p class="text-xs text-slate-400">Analytics AI</p>
                                </div>
                            ` : ''}
                        </div>
                    </div>

                    <!-- Navigation -->
                    <nav class="flex-1 p-4 space-y-2">
                        <button onclick="changeSection('inventario')" class="w-full flex items-center gap-3 px-4 py-3 rounded-xl transition-all duration-200 ${appState.activeSection === 'inventario' ? 'bg-gradient-to-r from-amber-500 to-yellow-500 text-white shadow-lg' : 'text-slate-400 hover:bg-slate-700/50 hover:text-white'}">
                            <i data-lucide="package" class="w-5 h-5"></i>
                            ${!appState.sidebarCollapsed ? '<span class="font-medium">Inventario</span>' : ''}
                        </button>
                        
                        <button onclick="changeSection('chat')" class="w-full flex items-center gap-3 px-4 py-3 rounded-xl transition-all duration-200 ${appState.activeSection === 'chat' ? 'bg-gradient-to-r from-amber-500 to-yellow-500 text-white shadow-lg' : 'text-slate-400 hover:bg-slate-700/50 hover:text-white'}">
                            <i data-lucide="message-square" class="w-5 h-5"></i>
                            ${!appState.sidebarCollapsed ? '<span class="font-medium">Chat IA</span>' : ''}
                        </button>
                        
                        <button onclick="changeSection('ventas')" class="w-full flex items-center gap-3 px-4 py-3 rounded-xl transition-all duration-200 ${appState.activeSection === 'ventas' ? 'bg-gradient-to-r from-amber-500 to-yellow-500 text-white shadow-lg' : 'text-slate-400 hover:bg-slate-700/50 hover:text-white'}">
                            <i data-lucide="bar-chart-3" class="w-5 h-5"></i>
                            ${!appState.sidebarCollapsed ? '<span class="font-medium">Ventas</span><span class="text-[10px] px-2 py-0.5 bg-slate-700 rounded-full text-slate-300 ml-auto">Próximamente</span>' : ''}
                        </button>
                    </nav>

                    <!-- User Profile -->
                    <div class="p-4 border-t border-slate-700">
                        <div class="flex items-center gap-3">
                            <div class="w-10 h-10 bg-gradient-to-br from-slate-600 to-slate-500 rounded-full flex items-center justify-center text-white font-bold">L</div>
                            ${!appState.sidebarCollapsed ? `
                                <div class="flex-1">
                                    <p class="text-sm font-semibold text-white">Luis</p>
                                    <p class="text-xs text-slate-400">Anforama</p>
                                </div>
                            ` : ''}
                        </div>
                    </div>

                    <!-- Collapse Button -->
                    <button onclick="toggleSidebar()" class="absolute -right-3 top-20 bg-slate-700 hover:bg-slate-600 text-white rounded-full p-1.5 shadow-lg transition-colors">
                        <i data-lucide="chevron-right" class="w-4 h-4 ${appState.sidebarCollapsed ? '' : 'rotate-180'} transition-transform"></i>
                    </button>
                </aside>
            `;
        }

        function renderInsight() {
            const stats = appState.stats || {};
            
            return `
                <div class="bg-gradient-to-br from-slate-800 to-slate-700 text-white p-6 shadow-xl relative overflow-hidden">
                    <div class="absolute top-0 right-0 w-32 h-32 bg-amber-400/10 rounded-full blur-3xl"></div>
                    <div class="absolute bottom-0 left-0 w-24 h-24 bg-yellow-400/10 rounded-full blur-2xl"></div>
                    
                    <div class="max-w-7xl mx-auto relative">
                        <div class="flex items-center gap-2 mb-4">
                            <i data-lucide="bar-chart-3" class="w-6 h-6 text-amber-400"></i>
                            <h2 class="text-2xl font-bold">Insight del Día</h2>
                        </div>
                        
                        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                            <div class="bg-white/10 backdrop-blur-sm rounded-xl p-5 border border-white/20">
                                <p class="text-sm mb-3">
                                    <span class="font-bold text-amber-300">${stats.mejor_canal_mercadolibre || 713} productos</span> tienen mejor margen en ML que en Anforama
                                </p>
                                <div class="w-full bg-white/20 rounded-full h-2.5 mb-2">
                                    <div class="bg-gradient-to-r from-amber-400 to-yellow-400 h-2.5 rounded-full" style="width: ${stats.porcentaje_ml || 64.76}%"></div>
                                </div>
                                <p class="text-xs text-white/70">${stats.porcentaje_ml || 64.76}% de tu catálogo</p>
                            </div>

                            <div class="bg-white/10 backdrop-blur-sm rounded-xl p-5 border border-white/20">
                                <p class="text-sm mb-2">Costo total de inventario:</p>
                                <p class="text-4xl font-bold text-amber-300">$${stats.costo_total_inventario || '142,837'}</p>
                            </div>
                        </div>
                    </div>
                </div>
            `;
        }

        function renderInventario() {
            const stats = appState.stats || {};
            
            return `
                <div class="max-w-7xl mx-auto space-y-6 animate-fadeIn">
                    <h2 class="text-3xl font-bold text-slate-800 mb-6">Dashboard de Inventario</h2>
                    
                    <!-- Stats Cards -->
                    <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
                        <div class="group relative bg-white rounded-2xl p-6 shadow-sm hover:shadow-xl transition-all border border-slate-100">
                            <div class="relative flex items-start justify-between">
                                <div>
                                    <p class="text-sm font-medium text-slate-600 mb-2">Total Productos</p>
                                    <p class="text-3xl font-bold text-slate-900">${stats.total_mlms || '1,101'}</p>
                                </div>
                                <div class="p-3 bg-gradient-to-br from-amber-500 to-orange-500 rounded-xl shadow-lg">
                                    <i data-lucide="package" class="w-5 h-5 text-white"></i>
                                </div>
                            </div>
                        </div>
                        
                        <div class="group relative bg-white rounded-2xl p-6 shadow-sm hover:shadow-xl transition-all border border-slate-100">
                            <div class="relative flex items-start justify-between">
                                <div>
                                    <p class="text-sm font-medium text-slate-600 mb-2">Mejor en ML</p>
                                    <p class="text-3xl font-bold text-slate-900 mb-1">${stats.mejor_canal_mercadolibre || '713'}</p>
                                    <p class="text-xs text-slate-500 font-medium">${stats.porcentaje_ml || '64.76'}%</p>
                                </div>
                                <div class="p-3 bg-gradient-to-br from-yellow-400 to-amber-500 rounded-xl shadow-lg">
                                    <i data-lucide="shopping-cart" class="w-5 h-5 text-white"></i>
                                </div>
                            </div>
                        </div>
                        
                        <div class="group relative bg-white rounded-2xl p-6 shadow-sm hover:shadow-xl transition-all border border-slate-100">
                            <div class="relative flex items-start justify-between">
                                <div>
                                    <p class="text-sm font-medium text-slate-600 mb-2">Mejor en Anforama</p>
                                    <p class="text-3xl font-bold text-slate-900 mb-1">${stats.mejor_canal_anforama || '388'}</p>
                                    <p class="text-xs text-slate-500 font-medium">${stats.porcentaje_anforama || '35.24'}%</p>
                                </div>
                                <div class="p-3 bg-gradient-to-br from-blue-500 to-cyan-500 rounded-xl shadow-lg">
                                    <i data-lucide="trending-up" class="w-5 h-5 text-white"></i>
                                </div>
                            </div>
                        </div>
                        
                        <div class="group relative bg-white rounded-2xl p-6 shadow-sm hover:shadow-xl transition-all border border-slate-100">
                            <div class="relative flex items-start justify-between">
                                <div>
                                    <p class="text-sm font-medium text-slate-600 mb-2">Margen Prom. ML</p>
                                    <p class="text-3xl font-bold text-slate-900">$${stats.margen_promedio_ml || '228'}</p>
                                </div>
                                <div class="p-3 bg-gradient-to-br from-emerald-500 to-teal-500 rounded-xl shadow-lg">
                                    <i data-lucide="dollar-sign" class="w-5 h-5 text-white"></i>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            `;
        }

        function renderChat() {
            return `
                <div class="max-w-7xl mx-auto space-y-6 animate-fadeIn">
                    <h2 class="text-3xl font-bold text-slate-800 mb-6">Asistente IA</h2>
                    
                    <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
                        <!-- Chat Area -->
                        <div class="lg:col-span-2">
                            <div class="bg-white rounded-2xl shadow-lg border border-slate-200/60 overflow-hidden">
                                <!-- Messages -->
                                <div id="chat-messages" class="h-[500px] overflow-y-auto p-6 space-y-6 bg-gradient-to-b from-slate-50/50 to-white">
                                    ${appState.messages.map(msg => `
                                        <div class="flex ${msg.type === 'user' ? 'justify-end' : 'justify-start'}">
                                            <div class="max-w-[85%]">
                                                <div class="rounded-2xl px-5 py-4 shadow-sm ${msg.type === 'user' ? 'bg-gradient-to-br from-slate-700 to-slate-600 text-white' : 'bg-white border border-slate-200'}">
                                                    <p class="text-sm leading-relaxed ${msg.type === 'user' ? 'text-white' : 'text-slate-700'}">${msg.content}</p>
                                                </div>
                                                <p class="text-xs text-slate-400 mt-1.5 ${msg.type === 'user' ? 'text-right' : 'text-left'}">${msg.timestamp}</p>
                                            </div>
                                        </div>
                                    `).join('')}
                                    
                                    ${appState.loading ? `
                                        <div class="flex justify-start">
                                            <div class="bg-white border border-slate-200 rounded-2xl px-5 py-4">
                                                <div class="flex gap-1">
                                                    <div class="w-2 h-2 bg-slate-400 rounded-full animate-bounce"></div>
                                                    <div class="w-2 h-2 bg-slate-400 rounded-full animate-bounce" style="animation-delay: 0.1s"></div>
                                                    <div class="w-2 h-2 bg-slate-400 rounded-full animate-bounce" style="animation-delay: 0.2s"></div>
                                                </div>
                                            </div>
                                        </div>
                                    ` : ''}
                                </div>

                                <!-- Input -->
                                <div class="border-t border-slate-200 bg-white p-6">
                                    <form onsubmit="handleChatSubmit(event)" class="flex gap-3">
                                        <input
                                            type="text"
                                            id="chat-input"
                                            placeholder="Pregúntame sobre tus productos de Mercado Libre..."
                                            class="flex-1 px-5 py-3.5 bg-slate-50 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-amber-400 focus:border-transparent text-slate-700 placeholder-slate-400"
                                            ${appState.loading ? 'disabled' : ''}
                                        />
                                        <button type="submit" class="px-6 py-3.5 bg-gradient-to-r from-amber-500 to-yellow-500 hover:from-amber-600 hover:to-yellow-600 text-white rounded-xl font-semibold shadow-lg shadow-amber-500/30 hover:shadow-xl transition-all flex items-center gap-2" ${appState.loading ? 'disabled' : ''}>
                                            <i data-lucide="send" class="w-5 h-5"></i>
                                        </button>
                                    </form>
                                </div>
                            </div>
                        </div>

                        <!-- Quick Questions -->
                        <div class="lg:col-span-1">
                            <div class="bg-white rounded-2xl shadow-lg border border-slate-200/60 p-6 sticky top-6">
                                <div class="flex items-center gap-2 mb-4">
                                    <i data-lucide="message-square" class="w-5 h-5 text-amber-500"></i>
                                    <h3 class="font-bold text-slate-800">Preguntas Rápidas</h3>
                                </div>
                                
                                <div class="space-y-2 max-h-[600px] overflow-y-auto pr-2 custom-scrollbar">
                                    ${quickQuestions.map(q => `
                                        <button onclick="sendQuickQuestion('${q}')" class="w-full text-left px-4 py-3 bg-gradient-to-r from-slate-50 to-slate-50/50 hover:from-amber-50 hover:to-yellow-50 border border-slate-200 hover:border-amber-300 rounded-xl text-sm text-slate-700 hover:text-amber-900 transition-all group">
                                            <span class="group-hover:translate-x-1 inline-block transition-transform">${q}</span>
                                        </button>
                                    `).join('')}
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            `;
        }

        function renderVentas() {
            return `
                <div class="max-w-7xl mx-auto space-y-6 animate-fadeIn">
                    <h2 class="text-3xl font-bold text-slate-800 mb-6">Análisis de Ventas</h2>
                    
                    <div class="bg-white rounded-2xl shadow-lg border border-slate-200/60 p-12 text-center">
                        <i data-lucide="bar-chart-3" class="w-20 h-20 text-amber-400 mx-auto mb-4"></i>
                        <h3 class="text-2xl font-bold text-slate-800 mb-2">Próximamente</h3>
                        <p class="text-slate-600">Esta sección estará disponible pronto</p>
                    </div>
                </div>
            `;
        }

        // Funciones de interacción
        function changeSection(section) {
            appState.activeSection = section;
            renderApp();
        }

        function toggleSidebar() {
            appState.sidebarCollapsed = !appState.sidebarCollapsed;
            renderApp();
        }

        function handleChatSubmit(event) {
            event.preventDefault();
            const input = document.getElementById('chat-input');
            const message = input.value.trim();
            
            if (message) {
                sendMessage(message);
                input.value = '';
            }
        }

        function sendQuickQuestion(question) {
            sendMessage(question);
        }

        // Inicializar app
        document.addEventListener('DOMContentLoaded', () => {
            renderApp();
            loadStats();
        });
    </script>
</body>
</html>
```

---

## 🔐 Archivo .gitignore

```
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
env/
ENV/

# Environment variables
.env

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db
```

---

## 🚀 Uso de la Aplicación

### Inicio Rápido

1. **Activar entorno virtual**
2. **Configurar .env con tu API Key de Claude**
3. **Ejecutar**: `python app.py`
4. **Abrir navegador**: http://localhost:5000

### Funcionalidades

- **Inventario**: Ver stats y métricas clave
- **Chat IA**: Hacer preguntas en lenguaje natural sobre tus productos
- **Preguntas Rápidas**: 20 consultas predefinidas con un click

---

## 📝 Notas Importantes

- La API Key de Claude debe estar configurada en `.env`
- El Google Sheets API URL ya está configurado
- La app corre en modo desarrollo por defecto (puerto 5000)
- Los datos se actualizan en tiempo real desde Google Sheets

---

## 🎯 Próximos Pasos

1. ✅ Probar en local
2. 🚀 Deploy a Railway
3. 📈 Agregar sección de Ventas
4. 🔧 Optimizaciones y mejoras

---

**Creado con ❤️ por Luis - Anforama**
