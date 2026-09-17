import { Gauge, Footprints, Radio, ScanLine } from "lucide-react";

export default function SensorCards({ data }) {
  const cards = [
    ["IMU", `${data ? "6 channels" : "Waiting"}`, Radio],
    [
      "Goniometer",
      data ? `${data.goniometer.knee_angle.toFixed(1)}°` : "--",
      Gauge,
    ],
    [
      "FSR × 5",
      data
        ? `${Object.values(data.fsr)
            .reduce((a, b) => a + b, 0)
            .toFixed(0)} load`
        : "--",
      ScanLine,
    ],
    [
      "Gait Analysis",
      data ? `${data.gait.symmetry.toFixed(0)}% symmetric` : "--",
      Footprints,
    ],
  ];
  return (
    <section className="overview">
      {cards.map(([label, value, Icon]) => (
        <div className="summary-card" key={label}>
          <Icon size={20} />
          <span>{label}</span>
          <strong>{value}</strong>
        </div>
      ))}
    </section>
  );
}
