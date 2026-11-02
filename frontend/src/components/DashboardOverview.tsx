import React from 'react';
import { 
  ShieldAlert, 
  Users, 
  Layers, 
  Brain, 
  Terminal, 
  Radio, 
  Database, 
  UserCheck, 
  BookOpen, 
  Activity, 
  Sparkles, 
  TrendingUp, 
  TrendingDown, 
  ArrowRight,
  ShieldCheck,
  CheckCircle2,
  Clock,
  Zap,
  Target
} from 'lucide-react';
import { Employee, SimulationCampaign, Cluster, SimulationEvent } from '../types';

interface DashboardOverviewProps {
  employees: Employee[];
  campaigns: SimulationCampaign[];
  clusters: Cluster[];
  events: SimulationEvent[];
  onNavigate: (viewId: string) => void;
  onLaunchEmployeeDemo: () => void;
}

export const DashboardOverview: React.FC<DashboardOverviewProps> = ({
  employees,
  campaigns,
  clusters,
  events,
  onNavigate,
  onLaunchEmployeeDemo,
}) => {
  const criticalEmployees = employees.filter(e => e.riskTier === 'Critical' || e.riskTier === 'High');
  const resilientEmployees = employees.filter(e => e.riskTier === 'Resilient');
  const avgSecurityScore = Math.round(employees.reduce((acc, e) => acc + e.riskScore, 0) / (employees.length || 1));

  return (
    <div className="space-y-6">
      {/* Top Hero Banner */}
      <div className="relative overflow-hidden p-6 sm:p-9 rounded-3xl bg-gradient-to-br from-slate-900/95 via-slate-900/80 to-[#0b1426] border border-cyan-500/30 shadow-2xl shadow-cyan-950/20 backdrop-blur-xl">
        <div className="absolute top-0 left-0 right-0 h-[1px] bg-gradient-to-r from-transparent via-cyan-400/50 to-transparent" />
        
        <div className="relative z-10 max-w-3xl space-y-3.5">
          <div className="flex items-center gap-2">
            <span className="px-3 py-0.5 rounded-full text-[11px] font-mono font-bold bg-cyan-950/90 text-cyan-300 border border-cyan-500/40 shadow-[0_0_12px_rgba(6,182,212,0.25)] flex items-center gap-1.5">
              <span className="w-1.5 h-1.5 rounded-full bg-cyan-400 animate-ping inline-block" />
              AI-POWERED ADAPTIVE ATTACK SIMULATION
            </span>
            <span className="text-slate-400 text-xs font-medium">• Final Year Project System</span>
          </div>

          <h1 className="text-2xl sm:text-4xl font-black text-white tracking-tight leading-tight">
            Cognitive Social Engineering <br className="hidden sm:inline" />
            <span className="bg-gradient-to-r from-cyan-300 via-sky-200 to-indigo-300 bg-clip-text text-transparent">
              Simulation & Defense Platform
            </span>
          </h1>

          <p className="text-sm text-slate-300 leading-relaxed font-normal">
            Continuously tests workforce resistance against spear-phishing emails and voice vishing calls. When an employee ignores an approach, the AI dynamically adapts its persona, urgency, and attack vector to pinpoint psychological vulnerabilities and deploy automated micro-training.
          </p>

          <div className="pt-3 flex items-center gap-3 flex-wrap">
            <button
              onClick={onLaunchEmployeeDemo}
              className="cyber-shimmer flex items-center gap-2.5 px-5 py-3 rounded-xl bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 text-white font-bold text-xs shadow-lg shadow-cyan-500/25 transition-all duration-200 hover:scale-[1.02] border border-cyan-300/30"
            >
              <Zap className="w-4 h-4 text-cyan-200" />
              <span>Launch Live Employee Sandbox (Interactive Test)</span>
            </button>

            <button
              onClick={() => onNavigate('reports')}
              className="flex items-center gap-2 px-4.5 py-3 rounded-xl bg-slate-900/90 hover:bg-slate-800 text-slate-200 font-semibold text-xs border border-slate-700/80 transition-all hover:border-cyan-500/40 shadow-sm"
            >
              <BookOpen className="w-4 h-4 text-cyan-400" />
              <span>View Executive CISO Audit Report</span>
            </button>
          </div>
        </div>

        {/* Ambient Decorative Radar Graphic */}
        <div className="absolute right-4 top-0 bottom-0 w-80 opacity-20 pointer-events-none hidden lg:flex items-center justify-center">
          <div className="w-72 h-72 rounded-full border border-cyan-500/60 animate-pulse flex items-center justify-center">
            <div className="w-52 h-52 rounded-full border border-cyan-400/40 flex items-center justify-center">
              <div className="w-28 h-28 rounded-full border border-cyan-300/60 flex items-center justify-center">
                <ShieldAlert className="w-8 h-8 text-cyan-400 opacity-60" />
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* KPI Cards Strip */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="cyber-card p-5 rounded-2xl relative overflow-hidden group">
          <div className="absolute top-0 left-0 right-0 h-1 bg-gradient-to-r from-emerald-500 to-teal-400 opacity-80" />
          <div className="flex items-center justify-between text-slate-400 text-xs">
            <span className="font-bold uppercase tracking-wider">Workforce Resilience</span>
            <div className="p-1.5 rounded-lg bg-emerald-950/60 border border-emerald-800/60">
              <ShieldCheck className="w-4 h-4 text-emerald-400" />
            </div>
          </div>
          <div className="text-3xl font-black text-white font-mono mt-3">
            {avgSecurityScore} <span className="text-xs font-normal text-slate-500">/ 100</span>
          </div>
          <div className="mt-2 flex items-center gap-1.5 text-[11px] text-emerald-400 font-semibold">
            <TrendingUp className="w-3.5 h-3.5" />
            <span>+14.2% after micro-training</span>
          </div>
        </div>

        <div className="cyber-card p-5 rounded-2xl relative overflow-hidden group">
          <div className="absolute top-0 left-0 right-0 h-1 bg-gradient-to-r from-cyan-500 to-blue-500 opacity-80" />
          <div className="flex items-center justify-between text-slate-400 text-xs">
            <span className="font-bold uppercase tracking-wider">Active Campaigns</span>
            <div className="p-1.5 rounded-lg bg-cyan-950/60 border border-cyan-800/60">
              <Activity className="w-4 h-4 text-cyan-400" />
            </div>
          </div>
          <div className="text-3xl font-black text-cyan-400 font-mono mt-3">
            {campaigns.filter(c => c.status === 'Active').length} Active
          </div>
          <div className="mt-2 text-[11px] text-slate-400 font-medium">
            {campaigns.length} total assessment pipelines
          </div>
        </div>

        <div className="cyber-card p-5 rounded-2xl relative overflow-hidden group">
          <div className="absolute top-0 left-0 right-0 h-1 bg-gradient-to-r from-rose-500 to-pink-500 opacity-80" />
          <div className="flex items-center justify-between text-slate-400 text-xs">
            <span className="font-bold uppercase tracking-wider">High Risk Personnel</span>
            <div className="p-1.5 rounded-lg bg-rose-950/60 border border-rose-800/60">
              <ShieldAlert className="w-4 h-4 text-rose-400" />
            </div>
          </div>
          <div className="text-3xl font-black text-rose-400 font-mono mt-3">
            {criticalEmployees.length} Targets
          </div>
          <div className="mt-2 text-[11px] text-rose-400/90 font-medium">
            Require targeted micro-drills
          </div>
        </div>

        <div className="cyber-card p-5 rounded-2xl relative overflow-hidden group">
          <div className="absolute top-0 left-0 right-0 h-1 bg-gradient-to-r from-amber-500 to-orange-400 opacity-80" />
          <div className="flex items-center justify-between text-slate-400 text-xs">
            <span className="font-bold uppercase tracking-wider">Mean Time to Report</span>
            <div className="p-1.5 rounded-lg bg-amber-950/60 border border-amber-800/60">
              <Clock className="w-4 h-4 text-amber-400" />
            </div>
          </div>
          <div className="text-3xl font-black text-amber-400 font-mono mt-3">
            114s
          </div>
          <div className="mt-2 flex items-center gap-1.5 text-[11px] text-emerald-400 font-semibold">
            <TrendingDown className="w-3.5 h-3.5" />
            <span>Faster by 4.2 minutes</span>
          </div>
        </div>
      </div>

      {/* Grid: 11 Feature Modules Quick Navigation */}
      <div>
        <div className="flex items-center justify-between mb-3 px-1">
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-400">
            System Feature Modules (All 11 Core Capabilities)
          </h3>
          <span className="text-[11px] text-cyan-400 font-mono">11/11 Implemented</span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {[
            {
              id: 'service-request',
              title: '1. Service Request Portal',
              desc: 'Enterprise clients scope and authorize assessments with legally binding ROE sign-off.',
              icon: ShieldAlert,
              color: 'text-rose-400',
              badge: 'Governance'
            },
            {
              id: 'employees',
              title: '2. Employee Data Collection',
              desc: 'Directory capturing emails, phone numbers, department hierarchies, and risk tiers.',
              icon: Users,
              color: 'text-cyan-400',
              badge: 'Directory'
            },
            {
              id: 'clustering',
              title: '3. Employee Clustering',
              desc: 'Unsupervised 2D behavioral feature space grouping staff by authority & urgency vectors.',
              icon: Layers,
              color: 'text-purple-400',
              badge: 'K-Means'
            },
            {
              id: 'ml-strategy',
              title: '4. ML-Based Analysis',
              desc: 'Contextual bandit & Bayesian recommendation engine matching tactics to clusters.',
              icon: Brain,
              color: 'text-indigo-400',
              badge: 'Intelligence'
            },
            {
              id: 'email-gen',
              title: '5. AI Email Generation',
              desc: 'Context-aware generative engine creating realistic spear-phishing with adjustable levers.',
              icon: Terminal,
              color: 'text-emerald-400',
              badge: 'Generative AI'
            },
            {
              id: 'tracking',
              title: '6. Email Telemetry Tracking',
              desc: 'Live telemetry recording delivery, pixel opens, link clicks, and PhishAlert reports.',
              icon: Radio,
              color: 'text-sky-400',
              badge: 'Real-time'
            },
            {
              id: 'vishing',
              title: '7 & 8. AI Voice Vishing & Transcripts',
              desc: 'Interactive two-way telephone social engineering simulator with audio speech synthesis.',
              icon: Activity,
              color: 'text-amber-400',
              badge: 'Voice AI'
            },
            {
              id: 'retraining',
              title: '9. Model Retraining Engine',
              desc: 'Continual learning pipeline with loss convergence history and hyperparameter tuning.',
              icon: Database,
              color: 'text-blue-400',
              badge: 'MLOps'
            },
            {
              id: 'scorecards',
              title: '10. Employee Security Scorecard',
              desc: 'Multi-axis radar charts measuring 6 psychological vulnerability axes per employee.',
              icon: UserCheck,
              color: 'text-teal-400',
              badge: 'Profiling'
            },
            {
              id: 'reports',
              title: '11. Analytics & Final Report',
              desc: 'Board-ready CISO audit reports, departmental heatmaps, and compliance readiness.',
              icon: BookOpen,
              color: 'text-emerald-400',
              badge: 'Reporting'
            },
          ].map((feat) => {
            const Icon = feat.icon;
            return (
              <div
                key={feat.id}
                onClick={() => onNavigate(feat.id)}
                className="p-5 bg-slate-900/70 border border-slate-800 hover:border-cyan-500/40 rounded-2xl cursor-pointer transition-all hover:scale-[1.01] hover:shadow-xl hover:shadow-cyan-500/5 group flex flex-col justify-between"
              >
                <div>
                  <div className="flex items-center justify-between mb-3">
                    <div className="p-2.5 rounded-xl bg-slate-950 border border-slate-800 group-hover:border-slate-700 transition-colors">
                      <Icon className={`w-5 h-5 ${feat.color}`} />
                    </div>
                    <span className="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-slate-950 text-slate-400 border border-slate-800">
                      {feat.badge}
                    </span>
                  </div>

                  <h4 className="text-sm font-bold text-white group-hover:text-cyan-300 transition-colors">
                    {feat.title}
                  </h4>
                  <p className="text-xs text-slate-400 mt-1 leading-relaxed">
                    {feat.desc}
                  </p>
                </div>

                <div className="mt-4 pt-3 border-t border-slate-800/80 flex items-center justify-between text-xs text-cyan-400 font-semibold">
                  <span>Explore Feature</span>
                  <ArrowRight className="w-3.5 h-3.5 group-hover:translate-x-1 transition-transform" />
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};
