import { ShieldAlert } from "lucide-react";
export default function RiskPanel({ risk, features }) {
  const score = risk?.score ?? 0;
  return (
    <div
      className={`risk-panel risk-${(risk?.category || "LOW").toLowerCase()}`}
    >
      <div className="section-heading">
        <div>
          <span className="eyebrow">DEMONSTRATION OUTPUT</span>
          <h2>
            <ShieldAlert size={20} /> OA risk score
          </h2>
        </div>
        <span className="risk-category">{risk?.category || "LOW"}</span>
      </div>
      <div className="risk-score">
        {score.toFixed(1)}
        <small>/100</small>
      </div>
      <p>Heuristic screening signal, not a medical diagnosis.</p>
      <h3>Key Simulated Risk Indicators</h3>
      <ul>
        <li>
          Reduced knee ROM <b>{features?.knee_rom?.toFixed(1) ?? "--"}°</b>
        </li>
        <li>
          Pressure asymmetry{" "}
          <b>{features?.medial_lateral_ratio?.toFixed(2) ?? "--"} ratio</b>
        </li>
        <li>
          Gait asymmetry{" "}
          <b>
            {features ? (100 - features.gait_symmetry * 100).toFixed(1) : "--"}%
          </b>
        </li>
        <li>
          Angular movement{" "}
          <b>{features?.angular_velocity?.toFixed(1) ?? "--"}°/s</b>
        </li>
      </ul>
    </div>
  );
}
