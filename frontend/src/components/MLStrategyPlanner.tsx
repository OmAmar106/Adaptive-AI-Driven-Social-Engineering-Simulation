import React, { useState } from 'react';
import { 
  Sparkles, 
  Brain, 
  Target, 
  Sliders, 
  ArrowRight, 
  CheckCircle2, 
  AlertTriangle, 
  Layers, 
  Cpu,
  Zap,
  TrendingUp,
  BarChart2
} from 'lucide-react';
import { ADAPTIVE_PIVOT_RULES } from '../data/mockData';
import { Cluster, Employee } from '../types';

interface MLStrategyPlannerProps {
  clusters: Cluster[];
  employees: Employee[];
  selectedCluster?: Cluster;
  onProceedToEmailGen: (cluster: Cluster, strategyParams: any) => void;
}

export const MLStrategyPlanner: React.FC<MLStrategyPlannerProps> = ({
  clusters,
  employees,
  selectedCluster: initialCluster,
  onProceedToEmailGen,
}) => {
  const [activeCluster, setActiveCluster] = useState<Cluster>(initialCluster || clusters[0]);
  const [urgencyWeight, setUrgencyWeight] = useState(75);
  const [authorityWeight, setAuthorityWeight] = useState(80);
  const [technicalDepth, setTechnicalDepth] = useState(40);
  const [adaptivePivotThreshold, setAdaptivePivotThreshold] = useState<'After 24h Ignore' | 'After Link Click' | 'Real-time Immediate'>('After 24h Ignore');

  // Compute cluster vulnerability stats
  const clusterMembers = employees.filter(e => e.clusterId === activeCluster.id);
  const avgUrgency = clusterMembers.reduce((sum, e) => sum + e.vulnerabilities.urgencyBias, 0) / (clusterMembers.length || 1);
  const avgAuthority = clusterMembers.reduce((sum, e) => sum + e.vulnerabilities.authorityDeference, 0) / (clusterMembers.length || 1);
  const avgVerification = clusterMembers.reduce((sum, e) => sum + e.vulnerabilities.lackOfVerification, 0) / (clusterMembers.length || 1);

  const handleLaunchGeneration = () => {
    onProceedToEmailGen(activeCluster, {
      urgencyWeight,
      authorityWeight,
      technicalDepth,
      adaptivePivotThreshold
    });
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 p-6 rounded-2xl bg-gradient-to-r from-slate-900 via-indigo-950/30 to-slate-900 border border-slate-800">
        <div>
          <div className="flex items-center gap-2 text-indigo-400 text-xs font-bold uppercase tracking-wider mb-1">
            <Brain className="w-4 h-4" /> Feature 4: Machine Learning Strategy Optimization
          </div>
          <h2 className="text-xl font-extrabold text-white">ML-Based Strategy & Awareness Planner</h2>
          <p className="text-xs text-slate-400 mt-1 max-w-2xl">
            Leverages multi-armed bandits and reinforcement learning to synthesize optimal social engineering attack vectors and targeted awareness curricula tailored to each employee segment's psychological vulnerabilities.
          </p>
        </div>

        <button
          onClick={handleLaunchGeneration}
          className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 text-white font-semibold text-xs shadow-lg shadow-cyan-500/20 transition-all shrink-0"
        >
          <Zap className="w-4 h-4" />
          <span>Deploy to AI Email Studio</span>
        </button>
      </div>

      {/* Cluster Switcher Pills */}
      <div className="flex items-center gap-2 overflow-x-auto pb-1">
        {clusters.map((c) => {
          const isSelected = c.id === activeCluster.id;
          return (
            <button
              key={c.id}
              onClick={() => setActiveCluster(c)}
              className={`px-3.5 py-2 rounded-xl text-xs font-semibold whitespace-nowrap transition-all border ${
                isSelected
                  ? 'bg-indigo-600 text-white border-indigo-500 shadow-md shadow-indigo-600/20'
                  : 'bg-slate-900/60 border-slate-800 text-slate-400 hover:border-slate-700 hover:text-slate-200'
              }`}
            >
              <div className="flex items-center gap-2">
                <span className="w-2 h-2 rounded-full" style={{ backgroundColor: c.color }} />
                <span>{c.name}</span>
              </div>
            </button>
          );
        })}
      </div>

      {/* Two Column Layout: ML Behavioral Diagnostics vs. Adaptive Attacker Decision Loop */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        
        {/* Left Column: Model Inferences & Recommended Strategy */}
        <div className="lg:col-span-6 space-y-6">
          <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 space-y-5">
            <div className="flex items-center justify-between pb-3 border-b border-slate-800">
              <div className="flex items-center gap-2">
                <Cpu className="w-4 h-4 text-cyan-400" />
                <h3 className="text-xs font-bold uppercase tracking-wider text-white">
                  Model Inferences: {activeCluster.name}
                </h3>
              </div>
              <span className="text-[10px] text-cyan-400 font-mono bg-cyan-950/60 px-2 py-0.5 rounded border border-cyan-800/60">
                Confidence: 94.8%
              </span>
            </div>

            {/* Diagnostic Bars */}
            <div className="space-y-3.5 text-xs">
              <div>
                <div className="flex justify-between mb-1">
                  <span className="text-slate-300 font-medium">Urgency Susceptibility Metric</span>
                  <span className="text-rose-400 font-mono font-bold">{avgUrgency.toFixed(0)}% (Critical)</span>
                </div>
                <div className="w-full h-2 bg-slate-800 rounded-full overflow-hidden">
                  <div className="h-full bg-rose-500 rounded-full" style={{ width: `${avgUrgency}%` }} />
                </div>
                <p className="text-[10px] text-slate-500 mt-0.5">
                  Employees in this group exhibit a 3.4x higher click-through rate when artificial deadlines under 2 hours are introduced.
                </p>
              </div>

              <div>
                <div className="flex justify-between mb-1">
                  <span className="text-slate-300 font-medium">Authority Deference Weight</span>
                  <span className="text-amber-400 font-mono font-bold">{avgAuthority.toFixed(0)}% (Elevated)</span>
                </div>
                <div className="w-full h-2 bg-slate-800 rounded-full overflow-hidden">
                  <div className="h-full bg-amber-500 rounded-full" style={{ width: `${avgAuthority}%` }} />
                </div>
                <p className="text-[10px] text-slate-500 mt-0.5">
                  Strong tendency to bypass secondary channel verification when sender identifies as executive or legal counsel.
                </p>
              </div>

              <div>
                <div className="flex justify-between mb-1">
                  <span className="text-slate-300 font-medium">Verification Protocol Failure Rate</span>
                  <span className="text-indigo-400 font-mono font-bold">{avgVerification.toFixed(0)}%</span>
                </div>
                <div className="w-full h-2 bg-slate-800 rounded-full overflow-hidden">
                  <div className="h-full bg-indigo-500 rounded-full" style={{ width: `${avgVerification}%` }} />
                </div>
                <p className="text-[10px] text-slate-500 mt-0.5">
                  Only 14% of cluster members cross-check sender email headers or consult verified telephone directories.
                </p>
              </div>
            </div>

            {/* ML Strategy Formulation */}
            <div className="p-4 bg-slate-950/70 border border-slate-800 rounded-xl space-y-2 text-xs">
              <span className="font-bold text-white flex items-center gap-1.5">
                <Target className="w-3.5 h-3.5 text-cyan-400" /> Prescribed AI Attacker Strategy
              </span>
              <p className="text-slate-300 leading-relaxed">
                Start with a time-sensitive financial invoice or wire notification. If no action is taken within 18 hours, pivot the attacker persona to an executive authority directive (CEO / CFO escalation) with a strict cutoff.
              </p>
            </div>

            {/* Strategy Adjustment Levers */}
            <div className="space-y-3 pt-2 border-t border-slate-800">
              <span className="text-xs font-bold uppercase tracking-wider text-slate-400 block">
                Tune AI Attack Simulation Parameters
              </span>

              <div>
                <div className="flex justify-between text-xs mb-1">
                  <span className="text-slate-300">Urgency Intensity Level</span>
                  <span className="font-mono text-cyan-400">{urgencyWeight}%</span>
                </div>
                <input
                  type="range"
                  min="10"
                  max="100"
                  value={urgencyWeight}
                  onChange={(e) => setUrgencyWeight(Number(e.target.value))}
                  className="w-full accent-cyan-500 bg-slate-800 h-1.5 rounded-lg appearance-none cursor-pointer"
                />
              </div>

              <div>
                <div className="flex justify-between text-xs mb-1">
                  <span className="text-slate-300">Executive Authority Posture</span>
                  <span className="font-mono text-cyan-400">{authorityWeight}%</span>
                </div>
                <input
                  type="range"
                  min="10"
                  max="100"
                  value={authorityWeight}
                  onChange={(e) => setAuthorityWeight(Number(e.target.value))}
                  className="w-full accent-cyan-500 bg-slate-800 h-1.5 rounded-lg appearance-none cursor-pointer"
                />
              </div>

              <div>
                <div className="flex justify-between text-xs mb-1">
                  <span className="text-slate-300">Technical Spoofing Depth</span>
                  <span className="font-mono text-cyan-400">{technicalDepth}%</span>
                </div>
                <input
                  type="range"
                  min="0"
                  max="100"
                  value={technicalDepth}
                  onChange={(e) => setTechnicalDepth(Number(e.target.value))}
                  className="w-full accent-cyan-500 bg-slate-800 h-1.5 rounded-lg appearance-none cursor-pointer"
                />
              </div>
            </div>
          </div>
        </div>

        {/* Right Column: Adaptive Attacker Multi-Turn Decision Pipeline */}
        <div className="lg:col-span-6 space-y-6">
          <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 space-y-5">
            <div className="flex items-center justify-between pb-3 border-b border-slate-800">
              <div className="flex items-center gap-2">
                <Zap className="w-4 h-4 text-amber-400" />
                <h3 className="text-xs font-bold uppercase tracking-wider text-white">
                  Multi-Turn Adaptive Pivot Decision Pipeline
                </h3>
              </div>
              <span className="text-[10px] text-amber-300 font-mono bg-amber-950/60 px-2 py-0.5 rounded border border-amber-800/60">
                Cognitive Attacker State Loop
              </span>
            </div>

            <p className="text-xs text-slate-400">
              Unlike static phishing simulators, if the employee does not interact with the initial vector, the AI attacker executes contextual branch adaptation:
            </p>

            <div className="space-y-3">
              {ADAPTIVE_PIVOT_RULES.map((rule) => {
                return (
                  <div key={rule.stepNumber} className="p-3.5 rounded-xl bg-slate-950/70 border border-slate-800 space-y-1.5">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-2">
                        <span className="w-5 h-5 rounded-full bg-cyan-950 text-cyan-400 font-mono text-[10px] font-bold flex items-center justify-center border border-cyan-800">
                          {rule.stepNumber}
                        </span>
                        <span className="text-xs font-bold text-white">{rule.tactic} Attack Phase</span>
                      </div>
                      <span className={`px-2 py-0.5 rounded text-[10px] font-semibold ${
                        rule.urgency === 'Extreme' ? 'bg-rose-950 text-rose-300 border border-rose-800' :
                        rule.urgency === 'High' ? 'bg-amber-950 text-amber-300 border border-amber-800' :
                        'bg-slate-800 text-slate-300'
                      }`}>
                        {rule.urgency} Urgency
                      </span>
                    </div>

                    <div className="text-[11px] text-slate-300 font-mono">
                      <strong>Persona:</strong> {rule.persona}
                    </div>

                    <div className="text-[11px] text-slate-400">
                      <strong>AI Pivot Logic:</strong> {rule.triggerCondition}
                    </div>

                    <div className="p-2 bg-slate-900/80 rounded-lg text-[10px] text-slate-300 border border-slate-800/60">
                      <span className="text-cyan-400 font-semibold">Subject Preview:</span> {rule.emailSubject}
                    </div>
                  </div>
                );
              })}
            </div>

            {/* Target Awareness Intervention */}
            <div className="p-4 rounded-xl bg-emerald-950/30 border border-emerald-800/40 text-xs space-y-1">
              <div className="flex items-center gap-2 font-bold text-emerald-300">
                <CheckCircle2 className="w-4 h-4" /> Recommended Personalized Micro-Training
              </div>
              <p className="text-slate-300">
                <strong>{activeCluster.recommendedTraining}</strong>: 7-minute targeted cognitive debrief assigned automatically if the employee fails the initial or adapted attack step.
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
