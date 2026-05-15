from flask import Flask, jsonify
import time

app = Flask(__name__)

@app.route("/")
def home():
    return "Servicio de inventario funcionando"

@app.route("/health")
def health():
    print("[INVENTARIO] Health check recibido", flush=True)
    return jsonify({
        "status": "ok",
        "servicio": "inventario"
    }), 200

@app.route("/inventario")
def consultar_inventario():
    inicio = time.time()
    print("[INVENTARIO] Consultando inventario", flush=True)

    inventario = [
        {"id": 1, "producto": "Zapatos", "cantidad": 12},
        {"id": 2, "producto": "Camisa", "cantidad": 25},
        {"id": 3, "producto": "Bolso", "cantidad": 8}
    ]

    fin = time.time()
    print(f"[INVENTARIO] Respuesta generada en {round(fin - inicio, 3)} s", flush=True)

    return jsonify({"inventario": inventario}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
