import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
} from "recharts";
export default function KneeAngleChart({ data, features }) {
  return (
    <div className="chart-wrap">
      <div className="section-heading">
        <div>
          <span className="eyebrow">GONIOMETER</span>
          <h2>Knee movement</h2>
        </div>
        <div className="mini-stats">
          <b>{features?.knee_rom?.toFixed(1) ?? "--"}°</b>
          <small>dynamic ROM</small>
        </div>
      </div>
      <ResponsiveContainer width="100%" height={250}>
        <LineChart data={data}>
          <XAxis dataKey="timestamp" hide />
          <YAxis domain={[70, 120]} width={34} />
          <Tooltip />
          <Line
            dataKey="goniometer.knee_angle"
            name="Knee angle"
            stroke="#178276"
            dot={false}
            strokeWidth={3}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
