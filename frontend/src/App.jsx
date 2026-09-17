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
  const [running, setRunning] = useState(true);
  const [mode, setMode] = useState("NORMAL");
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
      ws.onopen = () => {
        setConnected(true);
        send({ action: "start" });
      };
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
    send({ action: "mode", mode: nextMode });
  };
  const toggleRunning = () => {
    const next = !running;
    setRunning(next);
    send({ action: next ? "start" : "stop" });
  };
  const reset = () => {
    setHistory([]);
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

  return (
    <main>
      <Header
        connected={connected}
        running={running}
        mode={safeData.mode || mode}
      />
      <div className="shell">
        <div className="controls">
          <div>
            <span className="eyebrow">SCENARIO CONTROL</span>
            <h2>Simulation mode</h2>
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
            <button
              className="icon-button"
              onClick={toggleRunning}
              title={running ? "Stop simulation" : "Start simulation"}
            >
              {running ? <Pause size={17} /> : <Play size={17} />}
            </button>
            <button className="icon-button" onClick={reset} title="Reset">
              <RotateCcw size={17} />
            </button>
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
        Software-only simulation • thresholds are illustrative and not
        clinically validated
      </footer>
    </main>
  );
}
