import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from "recharts";
export default function IMUChart({ data }) {
  return (
    <div className="chart-wrap">
      <div className="section-heading">
        <div>
          <span className="eyebrow">MOVEMENT SIGNAL</span>
          <h2>IMU telemetry</h2>
        </div>
        <span className="unit">acceleration / gyro</span>
      </div>
      <ResponsiveContainer width="100%" height={250}>
        <LineChart data={data}>
          <XAxis dataKey="timestamp" hide />
          <YAxis width={34} />
          <Tooltip />
          <Legend />
          <Line
            dataKey="imu.acc_z"
            name="Acc Z"
            stroke="#ee775f"
            dot={false}
            strokeWidth={2}
          />
          <Line
            dataKey="imu.gyro_z"
            name="Gyro Z"
            stroke="#178276"
            dot={false}
            strokeWidth={2}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
