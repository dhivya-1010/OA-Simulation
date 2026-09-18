import { useEffect, useRef, useState } from "react";
import { Pause, Play, RotateCcw } from "lucide-react";
import Header from "./components/Header";
import SensorCards from "./components/SensorCards";
import IMUChart from "./components/IMUChart";
import KneeAngleChart from "./components/KneeAngleChart";
import FSRPressureMap from "./components/FSRPressureMap";
import DigitalTwin from "./components/DigitalTwin";
import GaitMetrics from "./components/GaitMetrics";
import RiskPanel from "./components/RiskPanel";

const WS_URL = "ws://127.0.0.1:8000/ws/sensors";
const modes = [
  ["NORMAL", "Normal"],
  ["MODERATE", "Moderate"],
  ["HIGH", "High-risk demonstration"],
];

export default function App() {
  const socket = useRef(null);
  const [connected, setConnected] = useState(false);
  const [status, setStatus] = useState("READY");
  const [mode, setMode] = useState("NORMAL");
  const [patient, setPatient] = useState({
    age: "",
    weight_kg: "",
    height_cm: "",
  });
  const [data, setData] = useState(null);
  const [history, setHistory] = useState([]);
  const send = (payload) =>
    socket.current?.readyState === WebSocket.OPEN &&
    socket.current.send(JSON.stringify(payload));

  useEffect(() => {
    let retry;
    const connect = () => {
      const ws = new WebSocket(WS_URL);
      socket.current = ws;
      ws.onopen = () => setConnected(true);
      ws.onmessage = (event) => {
        const next = JSON.parse(event.data);
        setData(next);
        setHistory((old) => [...old, next].slice(-70));
      };
      ws.onclose = () => {
        setConnected(false);
        retry = setTimeout(connect, 1500);
      };
      ws.onerror = () => ws.close();
    };
    connect();
    return () => {
      clearTimeout(retry);
      socket.current?.close();
    };
  }, []);

  const chooseMode = (nextMode) => {
    setMode(nextMode);
    if (status === "RUNNING") send({ action: "mode", mode: nextMode });
  };
  const start = () => {
    setStatus("RUNNING");
    send({ action: "start", mode, ...patient });
  };
  const stop = () => {
    setStatus("STOPPED");
    send({ action: "stop" });
  };
  const reset = () => {
    setStatus("READY");
    setHistory([]);
    setData(null);
    send({ action: "reset" });
  };
  const features = data?.features;
  const safeData = data || {
    goniometer: { knee_angle: 112 },
    fsr: {},
    imu: {},
    gait: { symmetry: 0, stance_ratio: 0, swing_ratio: 0 },
    risk: { score: 0, category: "LOW" },
    mode,
  };
  const updatePatient = (event) =>
    setPatient((current) => ({
      ...current,
      [event.target.name]: event.target.value,
    }));

  return (
    <main>
      <Header
        connected={connected}
        status={status}
        mode={safeData.mode || mode}
      />
      <div className="shell">
        <div className="controls">
          <div>
            <span className="eyebrow">SCENARIO CONTROL</span>
            <h2>Simulation setup</h2>
            <p className="setup-note">
              Synthetic sensor data begins only after START SIMULATION.
            </p>
          </div>
          <div className="setup-controls">
            <div className="patient-fields">
              <label>
                Age
                <input
                  name="age"
                  type="number"
                  min="1"
                  max="120"
                  placeholder="Age"
                  value={patient.age}
                  onChange={updatePatient}
                />
              </label>
              <label>
                Weight (kg)
                <input
                  name="weight_kg"
                  type="number"
                  min="1"
                  placeholder="Weight"
                  value={patient.weight_kg}
                  onChange={updatePatient}
                />
              </label>
              <label>
                Height (cm)
                <input
                  name="height_cm"
                  type="number"
                  min="1"
                  placeholder="Height"
                  value={patient.height_cm}
                  onChange={updatePatient}
                />
              </label>
            </div>
            <div className="mode-buttons">
              {modes.map(([value, label]) => (
                <button
                  className={mode === value ? "active" : ""}
                  onClick={() => chooseMode(value)}
                  key={value}
                >
                  {label}
                </button>
              ))}
              <button className="action-button start-button" onClick={start}>
                <Play size={17} /> START SIMULATION
              </button>
              <button className="action-button stop-button" onClick={stop}>
                <Pause size={17} /> STOP
              </button>
              <button className="action-button" onClick={reset}>
                <RotateCcw size={17} />
                RESET
              </button>
            </div>
          </div>
        </div>
        <SensorCards data={data} />
        <div className="grid-two">
          <IMUChart data={history} />
          <KneeAngleChart data={history} features={features} />
        </div>
        <div className="grid-three">
          <FSRPressureMap fsr={safeData.fsr} />
          <DigitalTwin angle={safeData.goniometer.knee_angle} />
          <GaitMetrics gait={safeData.gait} />
        </div>
        <RiskPanel risk={safeData.risk} features={features} />
      </div>
      <footer>
        <strong>SIMULATED SENSOR DATA</strong> • Prototype only — not a clinical
        diagnosis • thresholds are illustrative and not clinically validated
      </footer>
    </main>
  );
}
