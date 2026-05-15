from flask import Flask, jsonify
import requests
import time

app = Flask(__name__)

SERVICIOS = {
    "pedidos": "http://pedidos:5000",
    "inventario": "http://inventario:5000",
    "pagos": "http://pagos:5000"
}

metricas = {
    "pedidos": {"peticiones": 0, "errores": 0, "ultimo_tiempo_respuesta_s": None},
    "inventario": {"peticiones": 0, "errores": 0, "ultimo_tiempo_respuesta_s": None},
    "pagos": {"peticiones": 0, "errores": 0, "ultimo_tiempo_respuesta_s": None}
}

@app.route("/")
def home():
    return "Gateway funcionando - Sistema de Pedidos Distribuido"

@app.route("/health")
def health():
    return jsonify({
        "status": "ok",
        "servicio": "gateway"
    }), 200


def llamar_servicio(nombre_servicio, endpoint):
    url = f"{SERVICIOS[nombre_servicio]}{endpoint}"
    metricas[nombre_servicio]["peticiones"] += 1

    try:
        inicio = time.time()
        print(f"[GATEWAY] Consultando servicio {nombre_servicio} en {endpoint}", flush=True)

        response = requests.get(url, timeout=2)

        fin = time.time()
        tiempo_respuesta = round(fin - inicio, 3)
        metricas[nombre_servicio]["ultimo_tiempo_respuesta_s"] = tiempo_respuesta

        print(f"[GATEWAY] {nombre_servicio} respondió con código {response.status_code} en {tiempo_respuesta} s", flush=True)

        if response.status_code == 200:
            return jsonify(response.json()), 200

        metricas[nombre_servicio]["errores"] += 1
        return jsonify({
            "error": f"El servicio {nombre_servicio} respondió con error",
            "codigo_http": response.status_code,
            "detalle": response.json() if response.text else None
        }), 503

    except Exception as e:
        metricas[nombre_servicio]["errores"] += 1
        print(f"[ERROR] Servicio {nombre_servicio} no disponible: {str(e)}", flush=True)

        return jsonify({
            "error": f"Servicio {nombre_servicio} no disponible"
        }), 503


@app.route("/pedidos")
def pedidos():
    return llamar_servicio("pedidos", "/pedidos")

@app.route("/inventario")
def inventario():
    return llamar_servicio("inventario", "/inventario")

@app.route("/pagos")
def pagos():
    return llamar_servicio("pagos", "/pagos")


def verificar_health(nombre_servicio):
    url = f"{SERVICIOS[nombre_servicio]}/health"

    try:
        inicio = time.time()
        print(f"[MONITOREO] Verificando health de {nombre_servicio}", flush=True)

        response = requests.get(url, timeout=2)

        fin = time.time()
        tiempo_respuesta = round(fin - inicio, 3)

        if response.status_code == 200:
            print(f"[HEALTH] {nombre_servicio} disponible en {tiempo_respuesta} s", flush=True)
            return {
                "status": "ok",
                "disponible": True,
                "codigo_http": response.status_code,
                "tiempo_respuesta_s": tiempo_respuesta
            }

        print(f"[HEALTH] {nombre_servicio} respondió con error {response.status_code}", flush=True)
        return {
            "status": "error",
            "disponible": False,
            "codigo_http": response.status_code,
            "tiempo_respuesta_s": tiempo_respuesta
        }

    except Exception as e:
        print(f"[HEALTH] {nombre_servicio} caído: {str(e)}", flush=True)
        return {
            "status": "down",
            "disponible": False,
            "codigo_http": 503,
            "tiempo_respuesta_s": None
        }


@app.route("/monitoreo")
def monitoreo():
    resultado = {}

    for servicio in SERVICIOS:
        resultado[servicio] = verificar_health(servicio)

    estado_general = "ok"

    for servicio in resultado:
        if resultado[servicio]["disponible"] is False:
            estado_general = "alerta"

    return jsonify({
        "estado_general": estado_general,
        "servicios": resultado
    }), 200


@app.route("/metricas")
def ver_metricas():
    return jsonify({
        "metricas": metricas
    }), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
