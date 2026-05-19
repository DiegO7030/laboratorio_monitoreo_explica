from flask import Flask, jsonify
import time

app = Flask(__name__)

@app.route("/")
def home():
    return "Servicio de inventario funcionando"

@app.route("/health")
def health():
    return jsonify({
        "status": "ok",
        "servicio": "inventario"
    }), 200

@app.route("/inventario")
def consultar_inventario():
    try:
        inicio = time.time()
        print("[INVENTARIO] Consultando inventario", flush=True)

        inventario = [
            {"id": 1, "producto": "Zapatos", "cantidad": 12},
            {"id": 2, "producto": "Camisa", "cantidad": 25},
            {"id": 3, "producto": "Bolso", "cantidad": 8}
        ]

        fin = time.time()
        print(f"[INVENTARIO] Respondio en {round(fin - inicio, 3)} s", flush=True)

        return jsonify({"inventario": inventario}), 200
    
    except:
        print(f"[ERROR] Error al consultar inventario", flush=True), 503


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
