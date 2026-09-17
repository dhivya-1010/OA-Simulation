import { Activity, Wifi, WifiOff } from "lucide-react";

export default function Header({ connected, running, mode }) {
  return (
    <header className="topbar">
      <div>
        <div className="eyebrow">SMART INDIA HACKATHON 2026 / DIGITAL TWIN</div>
        <h1>
          <Activity size={28} /> OA Wearable Digital Twin
        </h1>
        <p>AI-Assisted Osteoarthritis Risk Screening</p>
      </div>
      <div className="header-status">
        <span className={`status-dot ${connected ? "online" : ""}`} />
        {connected ? "CONNECTED" : "DISCONNECTED"}
        <span className="running-pill">
          {running ? "Simulation Active" : "Simulation Paused"}
        </span>
        <span className="badge">Prototype using Simulated Sensor Data</span>
        <small>{mode}</small>
        {connected ? <Wifi size={18} /> : <WifiOff size={18} />}
      </div>
    </header>
  );
}
