import React, { useState } from 'react';
import { 
  UserCheck, 
  ShieldCheck, 
  ShieldAlert, 
  Clock, 
  Award, 
  BookOpen, 
  TrendingUp, 
  Crosshair, 
  CheckCircle2, 
  AlertTriangle,
  ChevronRight,
  ExternalLink,
  Flame,
  Zap
} from 'lucide-react';
import { Employee, TrainingModule } from '../types';
import { RadarChart } from './RadarChart';

interface EmployeeSecurityScorecardProps {
  employees: Employee[];
  trainingModules: TrainingModule[];
  selectedEmployee: Employee;
  onSelectEmployee: (employee: Employee) => void;
  onLaunchTest: (employee: Employee) => void;
}

export const EmployeeSecurityScorecard: React.FC<EmployeeSecurityScorecardProps> = ({
  employees,
  trainingModules,
  selectedEmployee: initialSelected,
  onSelectEmployee,
  onLaunchTest,
}) => {
  const [selectedEmp, setSelectedEmp] = useState<Employee>(initialSelected || employees[0]);

  const handleSelect = (emp: Employee) => {
    setSelectedEmp(emp);
    onSelectEmployee(emp);
  };

  const getScoreColor = (score: number) => {
    if (score >= 80) return { text: 'text-emerald-400', bg: 'bg-emerald-950/80', border: 'border-emerald-800' };
    if (score >= 50) return { text: 'text-amber-400', bg: 'bg-amber-950/80', border: 'border-amber-800' };
    return { text: 'text-rose-400', bg: 'bg-rose-950/80', border: 'border-rose-800' };
  };

  const scoreTheme = getScoreColor(selectedEmp.riskScore);

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 p-6 rounded-2xl bg-gradient-to-r from-slate-900 via-cyan-950/20 to-slate-900 border border-slate-800">
        <div>
          <div className="flex items-center gap-2 text-cyan-400 text-xs font-bold uppercase tracking-wider mb-1">
            <UserCheck className="w-4 h-4" /> Feature 10: Individual Resilience Profile
          </div>
          <h2 className="text-xl font-extrabold text-white">Employee Security Scorecard & Weak Area Analysis</h2>
          <p className="text-xs text-slate-400 mt-1 max-w-2xl">
            Granular breakdown of an employee's behavioral resistance, mean time to report (MTTR), persuasion vulnerabilities, and personalized training progress.
          </p>
        </div>

        <button
          onClick={() => onLaunchTest(selectedEmp)}
          className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-gradient-to-r from-rose-600 to-amber-600 hover:from-rose-500 hover:to-amber-500 text-white font-semibold text-xs shadow-lg shadow-rose-600/20 transition-all shrink-0"
        >
          <Crosshair className="w-4 h-4" />
          <span>Launch Adaptive Re-Test Drill</span>
        </button>
      </div>

      {/* Quick Employee Selector Strip */}
      <div className="flex items-center gap-2.5 overflow-x-auto pb-1">
        {employees.map((emp) => {
          const isSelected = emp.id === selectedEmp.id;
          return (
            <button
              key={emp.id}
              onClick={() => handleSelect(emp)}
              className={`flex items-center gap-2.5 px-3 py-2 rounded-xl text-xs font-semibold whitespace-nowrap transition-all border shrink-0 ${
                isSelected
                  ? 'bg-slate-800 text-white border-cyan-500 shadow-md shadow-cyan-500/10'
                  : 'bg-slate-900/60 border-slate-800 text-slate-400 hover:border-slate-700 hover:text-slate-200'
              }`}
            >
              <img src={emp.avatar} alt={emp.name} className="w-6 h-6 rounded-full object-cover" />
              <span>{emp.name}</span>
              <span className={`px-1.5 py-0.2 rounded text-[10px] font-mono ${
                emp.riskScore < 45 ? 'bg-rose-950 text-rose-300' : 'bg-slate-800 text-slate-300'
              }`}>
                {emp.riskScore}
              </span>
            </button>
          );
        })}
      </div>

      {/* Main Scorecard Overview */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        
        {/* Left Column: Profile Card + Multi-Axis Radar */}
        <div className="lg:col-span-5 space-y-6">
          <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 space-y-6">
            
            {/* Employee Header */}
            <div className="flex items-center gap-4">
              <img
                src={selectedEmp.avatar}
                alt={selectedEmp.name}
                className="w-16 h-16 rounded-2xl object-cover border-2 border-slate-700 shadow-lg"
              />
              <div>
                <div className="flex items-center gap-2">
                  <h3 className="text-lg font-bold text-white">{selectedEmp.name}</h3>
                  <span className={`px-2 py-0.5 rounded text-[10px] font-bold border uppercase tracking-wider ${scoreTheme.bg} ${scoreTheme.text} ${scoreTheme.border}`}>
                    {selectedEmp.riskTier}
                  </span>
                </div>
                <p className="text-xs text-slate-400 mt-0.5">{selectedEmp.role} • {selectedEmp.department}</p>
                <div className="text-[11px] font-mono text-cyan-400 mt-1">{selectedEmp.email}</div>
              </div>
            </div>

            {/* Big Security Score Meter */}
            <div className="p-4 rounded-xl bg-slate-950/80 border border-slate-800 flex items-center justify-between">
              <div>
                <span className="text-[10px] font-bold uppercase tracking-wider text-slate-400">
                  Calculated Security Awareness Score
                </span>
                <div className="text-xs text-slate-500 mt-0.5">Based on detection rate & unsafe reactions</div>
              </div>

              <div className="text-right">
                <span className={`text-3xl font-extrabold font-mono ${scoreTheme.text}`}>
                  {selectedEmp.riskScore}
                </span>
                <span className="text-slate-500 text-xs font-mono"> / 100</span>
              </div>
            </div>

            {/* Radar Chart: 6 Psychological Vulnerability Vectors */}
            <div>
              <div className="flex items-center justify-between mb-3">
                <span className="text-xs font-bold uppercase tracking-wider text-white">
                  Psychological Vulnerability Fingerprint
                </span>
                <span className="text-[10px] text-slate-500">Outer = Higher Risk</span>
              </div>

              <div className="p-4 bg-slate-950/70 border border-slate-800 rounded-2xl flex justify-center">
                <RadarChart
                  vulnerabilities={selectedEmp.vulnerabilities}
                  size={270}
                  color={selectedEmp.riskScore < 50 ? '#f43f5e' : '#06b6d4'}
                />
              </div>
            </div>

            {/* Key Sensitivity Flags */}
            <div className="space-y-1.5">
              <span className="text-xs font-bold uppercase tracking-wider text-slate-400 block mb-1">
                Organizational Sensitivity Tags
              </span>
              <div className="flex flex-wrap gap-1.5">
                {selectedEmp.tags.map((tag, idx) => (
                  <span key={idx} className="px-2 py-1 rounded bg-slate-800 text-slate-300 text-xs border border-slate-700">
                    🏷️ {tag}
                  </span>
                ))}
              </div>
            </div>
          </div>
        </div>

        {/* Right Column: Key Behavioral Metrics, History & Personalized Training */}
        <div className="lg:col-span-7 space-y-6">
          
          {/* Key Metrics Row */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
            <div className="p-4 bg-slate-900/70 border border-slate-800 rounded-xl">
              <span className="text-[10px] text-slate-500 uppercase font-bold tracking-wider">Simulations</span>
              <div className="text-lg font-bold text-white font-mono mt-1">
                {selectedEmp.stats.simulationsReceived} Tests
              </div>
              <span className="text-[10px] text-slate-400">Received to date</span>
            </div>

            <div className="p-4 bg-slate-900/70 border border-slate-800 rounded-xl">
              <span className="text-[10px] text-slate-500 uppercase font-bold tracking-wider">Detection Rate</span>
              <div className="text-lg font-bold text-cyan-400 font-mono mt-1">
                {((selectedEmp.stats.detectedCount / (selectedEmp.stats.simulationsReceived || 1)) * 100).toFixed(0)}%
              </div>
              <span className="text-[10px] text-slate-400">{selectedEmp.stats.detectedCount} reported</span>
            </div>

            <div className="p-4 bg-slate-900/70 border border-slate-800 rounded-xl">
              <span className="text-[10px] text-slate-500 uppercase font-bold tracking-wider">Mean Time to Report</span>
              <div className="text-lg font-bold text-amber-400 font-mono mt-1">
                {selectedEmp.stats.avgTimeToReportSec}s
              </div>
              <span className="text-[10px] text-slate-400">Speed to Alert SOC</span>
            </div>

            <div className="p-4 bg-slate-900/70 border border-slate-800 rounded-xl">
              <span className="text-[10px] text-slate-500 uppercase font-bold tracking-wider">Unsafe Actions</span>
              <div className="text-lg font-bold text-rose-500 font-mono mt-1">
                {selectedEmp.stats.unsafeActionsCount}
              </div>
              <span className="text-[10px] text-rose-400">Clicks / Submissions</span>
            </div>
          </div>

          {/* Weak Areas & Psychological Breakdown */}
          <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 space-y-4">
            <h4 className="text-xs font-bold uppercase tracking-wider text-white">
              Identified Cognitive Weak Areas
            </h4>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
              <div className="p-3.5 bg-slate-950/70 border border-slate-800 rounded-xl space-y-1">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-rose-300">Urgency Bias ({selectedEmp.vulnerabilities.urgencyBias}%)</span>
                  <Flame className="w-4 h-4 text-rose-400" />
                </div>
                <p className="text-slate-400 text-[11px] leading-relaxed">
                  Easily triggered by short artificial deadlines (under 2 hours) and threats of account suspension.
                </p>
              </div>

              <div className="p-3.5 bg-slate-950/70 border border-slate-800 rounded-xl space-y-1">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-amber-300">Authority Deference ({selectedEmp.vulnerabilities.authorityDeference}%)</span>
                  <AlertTriangle className="w-4 h-4 text-amber-400" />
                </div>
                <p className="text-slate-400 text-[11px] leading-relaxed">
                  Complies quickly with requests signed by C-level executives or legal counsel without verifying identity.
                </p>
              </div>
            </div>
          </div>

          {/* Assigned Personalized AI Micro-Training System */}
          <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 space-y-4">
            <div className="flex items-center justify-between pb-3 border-b border-slate-800">
              <div className="flex items-center gap-2">
                <BookOpen className="w-4 h-4 text-cyan-400" />
                <h4 className="text-xs font-bold uppercase tracking-wider text-white">
                  Personalized AI-Based Training System & Re-Test Loop
                </h4>
              </div>
              <span className="text-[10px] text-emerald-400 font-mono">
                {selectedEmp.stats.trainingCompletedCount} Modules Completed
              </span>
            </div>

            <p className="text-xs text-slate-400">
              The AI dynamically assigns micro-learning modules based on recent simulation failures, then schedules an adaptive follow-up test to measure measurable improvement.
            </p>

            <div className="space-y-3">
              {trainingModules.map((module) => (
                <div
                  key={module.id}
                  className="p-4 rounded-xl bg-slate-950/70 border border-slate-800 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3"
                >
                  <div className="space-y-1">
                    <div className="flex items-center gap-2">
                      <span className="text-xs font-bold text-white">{module.title}</span>
                      <span className="px-1.5 py-0.2 rounded bg-slate-800 text-slate-400 text-[10px]">
                        ⏱️ {module.durationMinutes} mins
                      </span>
                    </div>
                    <p className="text-[11px] text-slate-400 max-w-xl">{module.description}</p>
                    <div className="text-[10px] text-cyan-400 font-mono">
                      Target Flaw: {module.targetVulnerability}
                    </div>
                  </div>

                  <div className="flex items-center gap-3 shrink-0">
                    <div className="text-right">
                      <div className="text-xs font-mono font-bold text-emerald-400">
                        {module.preAssessmentAverage}% → {module.postAssessmentAverage}%
                      </div>
                      <div className="text-[9px] text-slate-500">Measurable Improvement</div>
                    </div>

                    <button
                      onClick={() => alert(`Starting interactive micro-module: ${module.title}. This interactive exercise debriefs the employee on recent simulation traps.`)}
                      className="px-3 py-1.5 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-semibold shadow-md transition-all"
                    >
                      {module.completed ? 'Review Drill' : 'Launch Module'}
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
