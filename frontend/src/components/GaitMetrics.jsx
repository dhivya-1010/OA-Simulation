export default function GaitMetrics({ gait }) {
  const items = [
    ["Gait symmetry", gait?.symmetry ?? 0, "%"],
    ["Stance", gait?.stance_ratio ?? 0, "%"],
    ["Swing", gait?.swing_ratio ?? 0, "%"],
  ];
  return (
    <div className="panel">
      <div className="section-heading">
        <div>
          <span className="eyebrow">WALK CYCLE</span>
          <h2>Gait metrics</h2>
        </div>
      </div>
      {items.map(([label, value, unit]) => (
        <div className="progress-row" key={label}>
          <div>
            <span>{label}</span>
            <b>
              {Number(value).toFixed(1)}
              {unit}
            </b>
          </div>
          <div className="progress">
            <i style={{ width: `${Math.min(100, value)}%` }} />
          </div>
        </div>
      ))}
    </div>
  );
}
