import React, { useState } from 'react';
import { 
  Layers, 
  Users, 
  Sparkles, 
  Brain, 
  Target, 
  ArrowRight, 
  CheckCircle, 
  ShieldAlert, 
  Zap,
  Info
} from 'lucide-react';
import { Cluster, Employee } from '../types';

interface EmployeeClusteringProps {
  clusters: Cluster[];
  employees: Employee[];
  onSelectClusterForStrategy: (cluster: Cluster) => void;
  onSelectEmployee: (employee: Employee) => void;
}

export const EmployeeClustering: React.FC<EmployeeClusteringProps> = ({
  clusters,
  employees,
  onSelectClusterForStrategy,
  onSelectEmployee,
}) => {
  const [selectedClusterId, setSelectedClusterId] = useState<string>(clusters[0]?.id || '');
  const [hoveredEmp, setHoveredEmp] = useState<Employee | null>(null);

  const activeCluster = clusters.find(c => c.id === selectedClusterId) || clusters[0];
  const clusterEmployees = employees.filter(e => e.clusterId === activeCluster?.id);

  // 2D Scatter coordinate normalization:
  // X = authorityDeference (0 to 100)
  // Y = urgencyBias (0 to 100)
  const mapWidth = 560;
  const mapHeight = 340;
  const padding = 45;

  const getCoord = (emp: Employee) => {
    const x = padding + (emp.vulnerabilities.authorityDeference / 100) * (mapWidth - padding * 2);
    // Invert Y so high urgency is at the top
    const y = padding + ((100 - emp.vulnerabilities.urgencyBias) / 100) * (mapHeight - padding * 2);
    return { x, y };
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 p-6 rounded-2xl bg-gradient-to-r from-slate-900 via-purple-950/20 to-slate-900 border border-slate-800">
        <div>
          <div className="flex items-center gap-2 text-purple-400 text-xs font-bold uppercase tracking-wider mb-1">
            <Layers className="w-4 h-4" /> Feature 3: Unsupervised Behavioral Segmentation
          </div>
          <h2 className="text-xl font-extrabold text-white">Employee Clustering & Vulnerability Profiles</h2>
          <p className="text-xs text-slate-400 mt-1 max-w-2xl">
            K-Means and hierarchical cognitive clustering groups employees by authority deference, urgency bias, and technical role sensitivity to prevent one-size-fits-all training failures.
          </p>
        </div>

        <button
          onClick={() => onSelectClusterForStrategy(activeCluster)}
          className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-gradient-to-r from-purple-600 to-indigo-600 hover:from-purple-500 hover:to-indigo-500 text-white font-semibold text-xs shadow-lg shadow-purple-500/20 transition-all shrink-0"
        >
          <Sparkles className="w-4 h-4" />
          <span>Generate ML Strategy for Cluster</span>
        </button>
      </div>

      {/* Cluster Selection Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-5 gap-3">
        {clusters.map((c) => {
          const isSelected = c.id === selectedClusterId;
          const memberCount = employees.filter(e => e.clusterId === c.id).length;

          return (
            <div
              key={c.id}
              onClick={() => setSelectedClusterId(c.id)}
              className={`p-4 rounded-xl cursor-pointer border transition-all ${
                isSelected
                  ? 'bg-slate-800/90 border-purple-500 shadow-lg shadow-purple-500/10 scale-[1.02]'
                  : 'bg-slate-900/60 border-slate-800 hover:border-slate-700'
              }`}
            >
              <div className="flex items-center justify-between">
                <span className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: c.color }} />
                <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-slate-950 text-slate-400">
                  {memberCount} Targets
                </span>
              </div>
              <h4 className="text-xs font-bold text-white mt-2 line-clamp-1">{c.name}</h4>
              <p className="text-[11px] text-slate-400 mt-1 line-clamp-2">{c.primaryVulnerability}</p>

              <div className="mt-3 pt-2 border-t border-slate-800/80 flex items-center justify-between text-[10px]">
                <span className="text-slate-500">Resilience:</span>
                <span className="font-mono font-bold text-slate-200">{c.avgRiskScore}/100</span>
              </div>
            </div>
          );
        })}
      </div>

      {/* Main Grid: 2D Behavioral Map + Cluster Deep-Dive */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        
        {/* Left Column: 2D Behavioral Feature Space Scatter Plot */}
        <div className="lg:col-span-7 bg-slate-900/80 border border-slate-800 rounded-2xl p-5 shadow-xl flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between pb-3 border-b border-slate-800">
              <div className="flex items-center gap-2">
                <Brain className="w-4 h-4 text-purple-400" />
                <h3 className="text-xs font-bold uppercase tracking-wider text-white">
                  2D Feature Space: Authority Deference vs. Urgency Bias
                </h3>
              </div>
              <span className="text-[10px] text-slate-400 font-mono">
                Click any node to inspect profile
              </span>
            </div>

            {/* Scatter SVG */}
            <div className="relative mt-3 w-full overflow-hidden flex justify-center">
              <svg viewBox={`0 0 ${mapWidth} ${mapHeight}`} className="w-full h-auto bg-slate-950/90 rounded-xl border border-slate-800">
                {/* Quadrant grid */}
                <line x1={mapWidth / 2} y1={padding} x2={mapWidth / 2} y2={mapHeight - padding} stroke="#1e293b" strokeDasharray="4 4" />
                <line x1={padding} y1={mapHeight / 2} x2={mapWidth - padding} y2={mapHeight / 2} stroke="#1e293b" strokeDasharray="4 4" />

                {/* Quadrant watermarks */}
                <text x={mapWidth - padding - 8} y={padding + 16} textAnchor="end" fill="#475569" className="text-[10px] font-mono">
                  HIGH AUTHORITY + HIGH URGENCY (CRITICAL RISK)
                </text>
                <text x={padding + 8} y={mapHeight - padding - 8} textAnchor="start" fill="#475569" className="text-[10px] font-mono">
                  LOW DEFERENCE + LOW URGENCY (RESILIENT)
                </text>

                {/* Axis labels */}
                <text x={mapWidth / 2} y={mapHeight - 12} textAnchor="middle" fill="#94a3b8" className="text-[10px] font-semibold">
                  Authority Deference Score (%) →
                </text>
                <text 
                  x={14} 
                  y={mapHeight / 2} 
                  textAnchor="middle" 
                  fill="#94a3b8" 
                  className="text-[10px] font-semibold" 
                  transform={`rotate(-90, 14, ${mapHeight / 2})`}
                >
                  Urgency Susceptibility (%) →
                </text>

                {/* Plot employee points */}
                {employees.map((emp) => {
                  const { x, y } = getCoord(emp);
                  const isCurrentCluster = emp.clusterId === selectedClusterId;
                  const clusterObj = clusters.find(c => c.id === emp.clusterId);
                  const nodeColor = clusterObj?.color || '#3b82f6';

                  return (
                    <g 
                      key={emp.id}
                      className="cursor-pointer transition-transform hover:scale-125"
                      onClick={() => onSelectEmployee(emp)}
                      onMouseEnter={() => setHoveredEmp(emp)}
                      onMouseLeave={() => setHoveredEmp(null)}
                    >
                      {/* Glow ring if in active cluster */}
                      {isCurrentCluster && (
                        <circle cx={x} cy={y} r="12" fill={nodeColor} opacity="0.2" className="animate-pulse" />
                      )}

                      <circle
                        cx={x}
                        cy={y}
                        r={isCurrentCluster ? "6.5" : "4.5"}
                        fill={nodeColor}
                        stroke="#0f172a"
                        strokeWidth="1.5"
                        opacity={isCurrentCluster ? "1.0" : "0.45"}
                      />
                    </g>
                  );
                })}
              </svg>
            </div>

            {/* Hovered Tooltip Bar */}
            <div className="mt-3 p-2 bg-slate-950/70 border border-slate-800 rounded-lg text-xs flex items-center justify-between min-h-[36px]">
              {hoveredEmp ? (
                <div className="flex items-center gap-3">
                  <span className="font-bold text-white">{hoveredEmp.name}</span>
                  <span className="text-slate-400 font-mono text-[11px]">{hoveredEmp.role} ({hoveredEmp.department})</span>
                  <span className="text-cyan-400 font-mono text-[11px]">
                    Auth: {hoveredEmp.vulnerabilities.authorityDeference}% | Urg: {hoveredEmp.vulnerabilities.urgencyBias}%
                  </span>
                </div>
              ) : (
                <span className="text-slate-500 text-[11px]">
                  Hover over any node in the scatter plot to inspect employee metrics.
                </span>
              )}
            </div>
          </div>

          <div className="mt-4 flex items-center gap-4 text-[11px] text-slate-400 justify-center">
            {clusters.map(c => (
              <span key={c.id} className="flex items-center gap-1.5">
                <span className="w-2.5 h-2.5 rounded-full inline-block" style={{ backgroundColor: c.color }} />
                <span>{c.name.split(' ')[0]}</span>
              </span>
            ))}
          </div>
        </div>

        {/* Right Column: Selected Cluster Deep-Dive */}
        <div className="lg:col-span-5 bg-slate-900/80 border border-slate-800 rounded-2xl p-6 space-y-5">
          <div className="flex items-start justify-between pb-4 border-b border-slate-800">
            <div>
              <div className="flex items-center gap-2">
                <span className="w-3 h-3 rounded-full" style={{ backgroundColor: activeCluster.color }} />
                <span className="font-mono text-xs text-purple-400 font-bold uppercase">{activeCluster.id}</span>
              </div>
              <h3 className="text-base font-bold text-white mt-1">{activeCluster.name}</h3>
              <p className="text-xs text-slate-400 mt-1">{activeCluster.description}</p>
            </div>
          </div>

          {/* Key Vulnerability Metrics */}
          <div className="space-y-3 text-xs">
            <div className="p-3 bg-slate-950/60 rounded-xl border border-slate-800">
              <span className="text-slate-500">Primary Attack Surface</span>
              <div className="text-sm font-bold text-rose-400 mt-0.5">
                ⚡ {activeCluster.primaryVulnerability}
              </div>
            </div>

            <div className="p-3 bg-slate-950/60 rounded-xl border border-slate-800">
              <span className="text-slate-500">AI Attacker Recommended Tactic</span>
              <div className="text-sm font-semibold text-amber-300 mt-0.5">
                🎯 {activeCluster.recommendedTactic}
              </div>
            </div>

            <div className="p-3 bg-slate-950/60 rounded-xl border border-slate-800">
              <span className="text-slate-500">Adaptive Micro-Training Assignment</span>
              <div className="text-sm font-semibold text-emerald-300 mt-0.5">
                📚 {activeCluster.recommendedTraining}
              </div>
            </div>
          </div>

          {/* Members in Cluster */}
          <div>
            <div className="flex items-center justify-between mb-2">
              <h4 className="text-xs font-bold uppercase tracking-wider text-slate-400">
                Segment Members ({clusterEmployees.length})
              </h4>
              <span className="text-[10px] text-slate-500">Target cohort</span>
            </div>

            <div className="space-y-2 max-h-48 overflow-y-auto pr-1">
              {clusterEmployees.map((emp) => (
                <div
                  key={emp.id}
                  onClick={() => onSelectEmployee(emp)}
                  className="p-2.5 rounded-lg bg-slate-950/60 border border-slate-800/80 hover:border-slate-700 flex items-center justify-between cursor-pointer transition-colors"
                >
                  <div className="flex items-center gap-2.5">
                    <img src={emp.avatar} alt={emp.name} className="w-7 h-7 rounded-full object-cover" />
                    <div>
                      <div className="text-xs font-semibold text-white">{emp.name}</div>
                      <div className="text-[10px] text-slate-400">{emp.role}</div>
                    </div>
                  </div>

                  <div className="text-right">
                    <span className="text-xs font-mono font-bold text-cyan-400">{emp.riskScore}</span>
                    <div className="text-[9px] text-slate-500">Score</div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <button
            onClick={() => onSelectClusterForStrategy(activeCluster)}
            className="w-full flex items-center justify-center gap-2 py-2.5 rounded-xl bg-purple-600 hover:bg-purple-500 text-white font-semibold text-xs transition-colors shadow-md shadow-purple-600/20"
          >
            <span>Proceed to ML Strategy Planner for {activeCluster.name.split(' ')[0]}</span>
            <ArrowRight className="w-4 h-4" />
          </button>
        </div>
      </div>
    </div>
  );
};
