from flask import Flask, jsonify
import time

app = Flask(__name__)

@app.route("/")
def home():
    return "Servicio de pedidos funcionando"

@app.route("/health")
def health():
    print("[PEDIDOS] Health check recibido", flush=True)
    return jsonify({
        "status": "ok",
        "servicio": "pedidos"
    }), 200

@app.route("/pedidos")
def listar_pedidos():
    try:
        inicio = time.time()
        print("[PEDIDOS] Consultando lista de pedidos", flush=True)

        pedidos = [
            {"id": 1, "cliente": "Ana", "producto": "Zapatos", "estado": "pendiente"},
            {"id": 2, "cliente": "Diego", "producto": "Camisa", "estado": "confirmado"},
            {"id": 3, "cliente": "Alejandra", "producto": "Bolso", "estado": "en proceso"}
        ]

        fin = time.time()
        print(f"[PEDIDOS] Respuesta generada en {round(fin - inicio, 3)} s", flush=True)

        return jsonify({"pedidos": pedidos}), 200
    
    except:
        print(f"[ERROR] Error pedidos no responde", flush=True), 503

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
