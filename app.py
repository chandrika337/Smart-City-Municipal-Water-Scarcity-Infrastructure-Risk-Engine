from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# Route 1: Serves the beautiful graphical user interface
@app.route("/")
def home():
    # Flask looks inside the 'templates' folder automatically for this file
    return render_template("index.html")

# Route 2: The Data Science API calculation engine
@app.route("/api/v1/predict", methods=["POST"])
def process_infrastructure_telemetry():
    # Capture the incoming JSON data packet from the HTML page
    metrics = request.get_json()
    
    district_name = metrics.get("district_name", "Unknown Zone")
    reservoir_capacity = float(metrics.get("reservoir_capacity", 0))
    population_density = float(metrics.get("population_density", 0))
    temperature = float(metrics.get("temperature", 0))
    pipe_pressure = float(metrics.get("pipe_pressure", 0))
    historical_consumption = float(metrics.get("historical_consumption", 0))

    # 1. Calculate environmental thermal load modifier on consumption demand
    thermal_modifier = 1.0 + max(0.0, (temperature - 25) * 0.03)
    projected_demand = historical_consumption * thermal_modifier
    
    # 2. Evaluate Municipal Scarcity Index Equation
    supply_safety_margin = reservoir_capacity / max(1.0, projected_demand)
    density_strain_index = population_density / 5000.0  # Normalized threshold value
    
    scarcity_score = (1.0 - supply_safety_margin) * 60 + (density_strain_index * 40)
    scarcity_score = max(0.0, min(100.0, float(scarcity_score)))
    
    # 3. Structural Pipe Pressure & Bursting Risk Assessment Matrix
    if pipe_pressure > 4.5:
        pressure_risk = (pipe_pressure - 4.5) * 25
    elif pipe_pressure < 1.5:
        pressure_risk = (1.5 - pipe_pressure) * 40  # Low pressure implies structural leakage
    else:
        pressure_risk = 5.0  # Safe operational equilibrium baseline
        
    infrastructure_risk = max(0.0, min(100.0, pressure_risk + (scarcity_score * 0.2)))
    
    # 4. Generate System Operations Operational Flag
    if scarcity_score > 70 or infrastructure_risk > 75:
        status_banner = "CRITICAL METRIC ALERT 🚨"
        status_color = "text-red-500"
    elif scarcity_score > 40 or infrastructure_risk > 45:
        status_banner = "ELEVATED SYSTEM RISK ⚠️"
        status_color = "text-amber-500"
    else:
        status_banner = "INFRASTRUCTURE STABLE ✅"
        status_color = "text-emerald-500"

    # Return structured data response as JSON to the browser window
    return jsonify({
        "district": district_name,
        "scarcity_percentage": round(scarcity_score, 1),
        "infrastructure_risk_percentage": round(infrastructure_risk, 1),
        "calculated_demand_mld": round(projected_demand, 1),
        "status_message": status_banner,
        "status_color_class": status_color
    })

if __name__ == "__main__":
    # Changed port to 8080 to permanently bypass the WinError 10048 port issue!
    app.run(host="127.0.0.1", port=8080, debug=True)