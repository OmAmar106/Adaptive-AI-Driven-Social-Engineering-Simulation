import React from 'react';

interface LossLineChartProps {
  data: { epoch: number; trainLoss: number; valLoss: number }[];
  width?: number;
  height?: number;
}

export const LossLineChart: React.FC<LossLineChartProps> = ({
  data,
  width = 540,
  height = 200,
}) => {
  if (!data || data.length === 0) return null;

  const padding = 36;
  const chartWidth = width - padding * 2;
  const chartHeight = height - padding * 2;

  const maxLoss = Math.max(...data.flatMap(d => [d.trainLoss, d.valLoss])) * 1.15;
  const minLoss = 0;

  const getX = (index: number) => padding + (index / (data.length - 1)) * chartWidth;
  const getY = (val: number) => padding + chartHeight - ((val - minLoss) / (maxLoss - minLoss)) * chartHeight;

  const trainPoints = data.map((d, i) => `${getX(i)},${getY(d.trainLoss)}`).join(' ');
  const valPoints = data.map((d, i) => `${getX(i)},${getY(d.valLoss)}`).join(' ');

  return (
    <div className="w-full overflow-x-auto">
      <svg viewBox={`0 0 ${width} ${height}`} className="w-full h-auto text-xs">
        {/* Horizontal grid lines */}
        {[0, 0.25, 0.5, 0.75, 1].map((ratio, idx) => {
          const y = padding + chartHeight * (1 - ratio);
          const lossVal = (minLoss + (maxLoss - minLoss) * ratio).toFixed(2);
          return (
            <g key={idx}>
              <line x1={padding} y1={y} x2={width - padding} y2={y} stroke="#1e293b" strokeDasharray="3 3" />
              <text x={padding - 8} y={y + 4} textAnchor="end" fill="#64748b" className="text-[10px]">
                {lossVal}
              </text>
            </g>
          );
        })}

        {/* X axis labels */}
        {data.map((d, i) => (
          <text key={i} x={getX(i)} y={height - 10} textAnchor="middle" fill="#64748b" className="text-[10px]">
            Ep {d.epoch}
          </text>
        ))}

        {/* Train Loss Line (Cyan) */}
        <polyline
          fill="none"
          stroke="#06b6d4"
          strokeWidth="2.5"
          points={trainPoints}
          strokeLinecap="round"
          strokeLinejoin="round"
        />
        {data.map((d, i) => (
          <circle key={`train-${i}`} cx={getX(i)} cy={getY(d.trainLoss)} r="3.5" fill="#06b6d4" />
        ))}

        {/* Validation Loss Line (Rose/Pink) */}
        <polyline
          fill="none"
          stroke="#f43f5e"
          strokeWidth="2.5"
          strokeDasharray="4 4"
          points={valPoints}
          strokeLinecap="round"
          strokeLinejoin="round"
        />
        {data.map((d, i) => (
          <circle key={`val-${i}`} cx={getX(i)} cy={getY(d.valLoss)} r="3.5" fill="#f43f5e" />
        ))}
      </svg>
      <div className="flex items-center justify-center gap-6 mt-2 text-xs text-slate-400">
        <span className="flex items-center gap-2">
          <span className="w-3 h-1 bg-cyan-400 rounded-full inline-block"></span> Train Loss (NLL)
        </span>
        <span className="flex items-center gap-2">
          <span className="w-3 h-1 bg-rose-500 border-dashed border-t-2 inline-block"></span> Validation Loss
        </span>
      </div>
    </div>
  );
};

interface MetricBarProps {
  label: string;
  value: number;
  max?: number;
  color?: string;
  suffix?: string;
}

export const MetricProgressBar: React.FC<MetricBarProps> = ({
  label,
  value,
  max = 100,
  color = 'bg-cyan-500',
  suffix = '%',
}) => {
  const percentage = Math.min(100, Math.max(0, (value / max) * 100));
  return (
    <div className="w-full">
      <div className="flex justify-between text-xs mb-1">
        <span className="text-slate-300 font-medium">{label}</span>
        <span className="text-slate-400 font-mono">{value}{suffix}</span>
      </div>
      <div className="w-full h-2 bg-slate-800 rounded-full overflow-hidden">
        <div
          className={`h-full ${color} rounded-full transition-all duration-700 ease-out`}
          style={{ width: `${percentage}%` }}
        />
      </div>
    </div>
  );
};
