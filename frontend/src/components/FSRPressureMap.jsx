const labels = [
  ["heel", "FSR 1 / HEEL"],
  ["medial", "FSR 2 / MEDIAL"],
  ["lateral", "FSR 3 / LATERAL"],
  ["forefoot_left", "FSR 4 / LEFT TOE"],
  ["forefoot_right", "FSR 5 / RIGHT TOE"],
];
export default function FSRPressureMap({ fsr = {} }) {
  return (
    <div className="panel">
      <div className="section-heading">
        <div>
          <span className="eyebrow">PLANTAR LOAD</span>
          <h2>Five-sensor pressure map</h2>
        </div>
      </div>
      <div className="foot-map">
        {labels.map(([key, label], index) => {
          const value = fsr[key] || 0;
          return (
            <div className={`pressure-sensor sensor-${index + 1}`} key={key}>
              <span
                style={{
                  width: `${18 + value * 0.52}px`,
                  height: `${18 + value * 0.52}px`,
                  opacity: 0.35 + value / 180,
                }}
              />{" "}
              <b>{value.toFixed(0)}%</b>
              <small>{label}</small>
            </div>
          );
        })}
      </div>
    </div>
  );
}
