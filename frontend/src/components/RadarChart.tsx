import React from 'react';

interface RadarChartProps {
  vulnerabilities: {
    urgencyBias: number;
    authorityDeference: number;
    lackOfVerification: number;
    peerProof: number;
    greedCuriosity: number;
    fearIntimidation: number;
  };
  size?: number;
  color?: string;
  fillOpacity?: number;
}

export const RadarChart: React.FC<RadarChartProps> = ({
  vulnerabilities,
  size = 280,
  color = '#06b6d4',
  fillOpacity = 0.35,
}) => {
  const categories = [
    { key: 'urgencyBias', label: 'Urgency Bias', value: vulnerabilities.urgencyBias },
    { key: 'authorityDeference', label: 'Authority Deference', value: vulnerabilities.authorityDeference },
    { key: 'lackOfVerification', label: 'Lack of Verification', value: vulnerabilities.lackOfVerification },
    { key: 'peerProof', label: 'Peer Social Proof', value: vulnerabilities.peerProof },
    { key: 'greedCuriosity', label: 'Greed / Curiosity', value: vulnerabilities.greedCuriosity },
    { key: 'fearIntimidation', label: 'Fear / Intimidation', value: vulnerabilities.fearIntimidation },
  ];

  const center = size / 2;
  const radius = (size / 2) - 42;
  const numAxes = categories.length;
  const angleStep = (Math.PI * 2) / numAxes;

  // Grid concentric circles
  const gridLevels = [0.25, 0.5, 0.75, 1.0];

  // Calculate polygon points for vulnerability data
  const points = categories.map((cat, i) => {
    const angle = i * angleStep - Math.PI / 2;
    const distance = (cat.value / 100) * radius;
    const x = center + distance * Math.cos(angle);
    const y = center + distance * Math.sin(angle);
    return `${x},${y}`;
  }).join(' ');

  return (
    <div className="flex flex-col items-center justify-center relative">
      <svg width={size} height={size} className="overflow-visible">
        <defs>
          <radialGradient id="radarGlow" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stopColor={color} stopOpacity="0.45" />
            <stop offset="70%" stopColor={color} stopOpacity="0.25" />
            <stop offset="100%" stopColor={color} stopOpacity="0.05" />
          </radialGradient>
          <filter id="vertexGlow" x="-50%" y="-50%" width="200%" height="200%">
            <feGaussianBlur in="SourceGraphic" stdDeviation="2.5" result="blur" />
            <feMerge>
              <feMergeNode in="blur" />
              <feMergeNode in="SourceGraphic" />
            </feMerge>
          </filter>
        </defs>

        {/* Background Grids */}
        {gridLevels.map((lvl, index) => {
          const r = radius * lvl;
          const gridPoints = Array.from({ length: numAxes }).map((_, i) => {
            const angle = i * angleStep - Math.PI / 2;
            const x = center + r * Math.cos(angle);
            const y = center + r * Math.sin(angle);
            return `${x},${y}`;
          }).join(' ');

          return (
            <polygon
              key={index}
              points={gridPoints}
              fill={index === gridLevels.length - 1 ? 'rgba(15, 23, 42, 0.4)' : 'none'}
              stroke="#334155"
              strokeDasharray={lvl === 1.0 ? 'none' : '3 3'}
              strokeWidth="1"
            />
          );
        })}

        {/* Axes lines */}
        {categories.map((_, i) => {
          const angle = i * angleStep - Math.PI / 2;
          const x = center + radius * Math.cos(angle);
          const y = center + radius * Math.sin(angle);
          return (
            <line
              key={i}
              x1={center}
              y1={center}
              x2={x}
              y2={y}
              stroke="#1e293b"
              strokeWidth="1.5"
            />
          );
        })}

        {/* Data polygon */}
        <polygon
          points={points}
          fill="url(#radarGlow)"
          stroke={color}
          strokeWidth="2.5"
          className="transition-all duration-500 ease-out filter drop-shadow-[0_0_10px_rgba(6,182,212,0.5)]"
        />

        {/* Data points */}
        {categories.map((cat, i) => {
          const angle = i * angleStep - Math.PI / 2;
          const distance = (cat.value / 100) * radius;
          const x = center + distance * Math.cos(angle);
          const y = center + distance * Math.sin(angle);
          return (
            <circle
              key={i}
              cx={x}
              cy={y}
              r="4.5"
              fill={color}
              stroke="#070b14"
              strokeWidth="2"
              filter="url(#vertexGlow)"
            />
          );
        })}

        {/* Axis Labels */}
        {categories.map((cat, i) => {
          const angle = i * angleStep - Math.PI / 2;
          const labelDist = radius + 24;
          const x = center + labelDist * Math.cos(angle);
          const y = center + labelDist * Math.sin(angle);
          return (
            <text
              key={i}
              x={x}
              y={y}
              textAnchor="middle"
              dominantBaseline="middle"
              className="text-[10px] font-medium fill-slate-300"
            >
              {cat.label} ({cat.value}%)
            </text>
          );
        })}
      </svg>
    </div>
  );
};
