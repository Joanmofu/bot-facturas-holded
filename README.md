# 🚀 AI Invoice Automator: Gmail ➡️ Holded

[![Python](https://img.shields.io/badge/Python-3.9%2B-blue?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![AI Powered](https://img.shields.io/badge/AI-Gemini%201.5%20Flash-magenta?style=for-the-badge&logo=google&logoColor=white)](https://deepmind.google/technologies/gemini/)
[![Holded API](https://img.shields.io/badge/Integration-Holded%20ERP-black?style=for-the-badge)](https://www.holded.com/)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](./LICENSE)

> **Adiós a la contabilidad manual.** Este bot vigila tu correo, detecta facturas usando Inteligencia Artificial, extrae los datos automáticamente y las contabiliza en tu ERP (Holded) en segundos.

---

## 🧠 ¿Cómo funciona?

El sistema actúa como un contable autónomo que trabaja 24/7:

1.  **📩 Vigilancia Activa:** Se conecta a Gmail mediante IMAP y detecta correos no leídos en tiempo real.
2.  **👀 Filtrado Inteligente (AI):** Usa **Google Gemini** para leer el asunto y el cuerpo del correo. ¿Es spam? ¿Es publicidad? ¿O es una factura real? La IA decide.
3.  **📄 Extracción de Datos:** Si detecta una factura (PDF), la descarga y lee su contenido. Gemini extrae:
    * Conceptos (Items)
    * Unidades y Precios
    * Impuestos
4.  **☁️ Subida a Holded:** Crea el documento de compra en la API de Holded y **adjunta el PDF original** automáticamente.

---

## 🛠️ Stack Tecnológico

* **Lenguaje:** Python 3.x
* **Inteligencia Artificial:** Google Generative AI (`Gemini 1.5 Flash`)
* **PDF Parsing:** PyMuPDF (`fitz`)
* **Conectividad:** `imap-tools` (Gmail) y `requests` (API REST Holded)

---

## 🚀 Instalación y Uso

### 1. Clonar el repositorio
```bash
git clone [https://github.com/TU_USUARIO/TU_REPO.git](https://github.com/TU_USUARIO/TU_REPO.git)
cd TU_REPO
