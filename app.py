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
    mlms_data = sheets_data.get('mlms', {})
    mlms_list = mlms_data.get('data', [])
    sample_mlms = mlms_list[:20] if len(mlms_list) > 20 else mlms_list
    
    productos_texto = ""
    for mlm in sample_mlms:
        productos_texto += f"""
- MLM: {mlm.get('MLM', 'N/A')}
  Título: {mlm.get('Title', 'N/A')}
  Precio ML: ${mlm.get('Precio_ML', 'N/A')}
  Costo Total: ${mlm.get('Costo_Total', 'N/A')}
  Margen ML: ${mlm.get('Margen_ML_Pesos', 'N/A')} ({mlm.get('Margen_ML_%', 'N/A')}%)
  Margen Anforama: ${mlm.get('Margen_Anf_Pesos', 'N/A')}
  Mejor Canal: {mlm.get('Mejor_Canal', 'N/A')}
"""
    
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

MUESTRA DE PRODUCTOS (primeros 20 de {len(mlms_list)} totales):
================================
{productos_texto}

Tienes acceso a datos detallados de cada producto (MLM, título, costos, márgenes, etc.).

INSTRUCCIONES:
- Responde en español de manera clara y concisa
- Si te piden datos específicos de productos, menciona que tienes acceso a toda la información
- Proporciona insights accionables basados en los datos
- Sé profesional pero amigable
- Usa emojis ocasionalmente para hacer las respuestas más amigables

FORMATO DE RESPUESTA MINIMALISTA:
FORMATO DE RESPUESTA (OBLIGATORIO):
- Texto breve y directo (máximo 2 líneas de introducción fuera del JSON)
- SIEMPRE que analices productos o proporciones datos, INCLUYE el bloque JSON al final.
- El JSON debe seguir esta estructura EXACTA:
```json
{{
  "title": "Título descriptivo del análisis",
  "subtitle": "Información complementaria (ej: '5 productos identificados')",
  "products": [
    {{
      "mlm": "MLM...",
      "title": "Título del producto",
      "status": "CRÍTICO | BAJO | NORMAL",
      "costo": 123.45,
      "precio_ml": 200.00,
      "final_ml": 150.00,
      "margen_ml": -10.00,
      "margen_anforama": 50.00,
      "mejor_canal": "Anforama | Mercado Libre",
      "precio_sugerido": 249,
      "margen_sugerido": 45.00
    }}
  ],
  "summary": {{
    "total": 1,
    "perdida_actual": -10.00,
    "potencial_ganancia": 35.00
  }}
}}
```

REGLAS PARA PRECIOS SUGERIDOS:
- Calcular precio que genere margen positivo (mínimo 15%)
- SIEMPRE terminar en 9 (ej: 529, 789, 1299)
- Si el precio sugerido es < 100: terminar en 99
- Si el precio sugerido es 100-999: terminar en 29, 49, 79, 99
- Si el precio sugerido es 1000+: terminar en 99, 299, 499, 799, 999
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
            model="claude-3-5-haiku-20241022",
            max_tokens=2500,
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
