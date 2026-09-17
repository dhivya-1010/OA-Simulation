import { RotateCw } from "lucide-react";
export default function DigitalTwin({ angle = 112 }) {
  const rotation = Math.max(-22, Math.min(25, (112 - angle) * 1.8));
  return (
    <div className="panel twin">
      <div className="section-heading">
        <div>
          <span className="eyebrow">LIVE MODEL</span>
          <h2>Digital twin</h2>
        </div>
        <RotateCw size={18} />
      </div>
      <div className="leg">
        <div className="thigh">
          THIGH
          <br />
          <i>IMU</i>
        </div>
        <div
          className="knee-joint"
          style={{ transform: `rotate(${rotation}deg)` }}
        >
          KNEE
        </div>
        <div className="shin">
          SHIN
          <br />
          <i>IMU</i>
        </div>
        <div className="shoe">
          SHOE <em>5 FSR</em>
        </div>
      </div>
      <div className="twin-readout">
        Knee angle <strong>{angle.toFixed(1)}°</strong>
      </div>
    </div>
  );
}
