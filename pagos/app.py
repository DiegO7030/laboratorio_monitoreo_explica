from flask import Flask, jsonify
import time

app = Flask(__name__)

contador_pagos = 0

@app.route("/")
def home():
    return "Servicio de pagos funcionando"

@app.route("/health")
def health():
    print("[PAGOS] Health check recibido", flush=True)
    return jsonify({
        "status": "ok",
        "servicio": "pagos"
    }), 200

@app.route("/pagos")
def procesar_pagos():
    global contador_pagos
    contador_pagos += 1
    try:
        inicio = time.time()
        print(f"[PAGOS] Intento de procesamiento número {contador_pagos}", flush=True)

        # Simulación del problema: el servicio de pagos falla constantemente.
        # En este ejemplo falla cada 2 peticiones.
        if contador_pagos % 2 == 0:
            print("[PAGOS] Error simulado en el servicio de pagos", flush=True)
            return jsonify({
                "error": "Fallo simulado en pagos",
                "intento": contador_pagos
            }), 500

        fin = time.time()
        print(f"[PAGOS] Pago procesado en {round(fin - inicio, 3)} s", flush=True)

        return jsonify({
            "mensaje": "Pago procesado correctamente",
            "intento": contador_pagos
        }), 200
    
    except:
        print(f"[ERROR] Error al procesar pago", flush=True), 503

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
