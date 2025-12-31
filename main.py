import time
import os
import json
import requests
import fitz  # PyMuPDF
from datetime import date
import google.generativeai as genai
from imap_tools import MailBox, AND
import sys

# Importar credenciales de forma segura
try:
    from secrets import EMAIL_USER, EMAIL_PASS, GOOGLE_API_KEY, HOLDED_API_KEY, CONTACT_ID
except ImportError:
    print("❌ Error: Crea el archivo 'secrets.py' con tus claves.")
    sys.exit()

# --- CONFIGURACIÓN ---
DOWNLOAD_FOLDER = "/home/joan/Música/Proyectos/Holded/descargas"

# Configurar IA
genai.configure(api_key=GOOGLE_API_KEY)
model = genai.GenerativeModel('gemini-1.5-flash') 

# --- FUNCIONES IA ---

def ia_analizar_email(asunto, cuerpo, remitente):
    """Filtra si es factura (SI/NO)"""
    prompt = f"""
    Analiza este correo. Remitente: {remitente}. Asunto: {asunto}. Cuerpo: {cuerpo[:400]}.
    ¿Es una factura o ticket de compra? Responde SOLAMENTE "SI" o "NO".
    """
    try:
        res = model.generate_content(prompt)
        return "SI" in res.text.strip().upper()
    except:
        return False

def ia_extraer_items_pdf(ruta_pdf):
    """Extrae datos del PDF para Holded"""
    try:
        texto = ""
        with fitz.open(ruta_pdf) as doc:
            for page in doc: texto += page.get_text()
        
        prompt = f"""
        Extrae los items de esta factura en formato JSON para la API de Holded.
        Texto de la factura: {texto}
        
        FORMATO JSON ESPERADO:
        {{
            "items": [
                {{ "name": "Nombre producto", "units": 1, "subtotal": 10.5, "taxes": ["21"] }}
            ]
        }}
        - "subtotal" es el precio unitario SIN IVA.
        - Devuelve SOLO el JSON sin explicaciones ni markdown.
        """
        res = model.generate_content(prompt)
        clean_json = res.text.replace("```json", "").replace("```", "").strip()
        
        data = json.loads(clean_json)
        
        # Añadir campos obligatorios que la IA a veces olvida
        final_payload = {
            "docType": "purchase",
            "contactId": CONTACT_ID,
            "date": int(time.time()),
            "items": data.get("items", []) # Aseguramos que coge la lista de items
        }
        return final_payload
        
    except Exception as e:
        print(f"   Error IA leyendo PDF: {e}")
        return None

# --- CONEXIÓN HOLDED ---

def subir_a_holded(payload, ruta_pdf):
    print("    Subiendo a Holded...")
    headers = {"key": HOLDED_API_KEY, "Content-Type": "application/json"}
    
    # 1. Crear Documento (URL Genérica corregida)
    url_crear = "https://api.holded.com/api/invoicing/v1/documents"
    
    try:
        # Convertimos el diccionario a JSON string y bytes para evitar errores de codificación
        json_data = json.dumps(payload).encode('utf-8')
        r = requests.post(url_crear, headers=headers, data=json_data)
        
        if r.status_code in [200, 201]:
            respuesta = r.json()
            doc_id = respuesta.get("id")
            print(f"       ✅ Compra creada (ID: {doc_id})")
            
            # 2. Adjuntar PDF
            if doc_id:
                with open(ruta_pdf, 'rb') as f:
                    url_attach = f"https://api.holded.com/api/invoicing/v1/documents/purchase/{doc_id}/attach"
                    # Nota: Para adjuntar archivos NO se pone Content-Type json en los headers
                    headers_file = {"key": HOLDED_API_KEY} 
                    r_att = requests.post(url_attach, headers=headers_file, files={'file': f})
                    
                    if r_att.status_code in [200, 201]:
                        print("       📎 PDF adjuntado correctamente.")
                    else:
                        print(f"       ⚠️ Factura creada, pero falló el PDF: {r_att.text}")
        else:
            print(f"      ❌ Error Holded: {r.status_code} - {r.text}")
            
    except Exception as e:
        print(f"       Error conexión: {e}")

# --- MAIN LOOP ---

def main():
    if not os.path.exists(DOWNLOAD_FOLDER):
        os.makedirs(DOWNLOAD_FOLDER)

    print(f"🤖 VIGILANTE ACTIVO: {date.today()} | Ctrl+C para salir")

    while True:
        try:
            with MailBox('imap.gmail.com').login(EMAIL_USER, EMAIL_PASS) as mailbox:
                # Buscamos correos de HOY no leídos
                criterios = AND(date_gte=date.today(), seen=False)
                
                for msg in mailbox.fetch(criterios, mark_seen=True):
                    print(f"\n📩 Procesando: {msg.subject}")

                    pdfs = [att for att in msg.attachments if att.filename.lower().endswith('.pdf')]
                    
                    if not pdfs:
                        print("   -> Sin PDF. Saltando.")
                        continue

                    if ia_analizar_email(msg.subject, msg.text, msg.from_):
                        print("   -> 🧠 IA: Es una factura.")
                        
                        archivo = pdfs[0]
                        ruta_final = os.path.join(DOWNLOAD_FOLDER, archivo.filename)
                        with open(ruta_final, 'wb') as f:
                            f.write(archivo.payload)
                        
                        payload_holded = ia_extraer_items_pdf(ruta_final)
                        
                        if payload_holded:
                            subir_a_holded(payload_holded, ruta_final)
                    else:
                        print("   -> 🧠 IA: No parece una factura.")
            
            print(".", end="", flush=True)
            time.sleep(60)

        except KeyboardInterrupt:
            print("\n👋 Vigilante detenido.")
            break
        except Exception as e:
            print(f"\n❌ Error de conexión (reintentando...): {e}")
            time.sleep(60)

if __name__ == "__main__":
    main()