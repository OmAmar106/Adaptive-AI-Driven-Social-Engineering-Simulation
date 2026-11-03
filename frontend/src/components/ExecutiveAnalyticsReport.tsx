import React, { useState } from 'react';
import { 
  BarChart3, 
  FileText, 
  Download, 
  Printer, 
  TrendingUp, 
  TrendingDown, 
  ShieldCheck, 
  AlertTriangle, 
  CheckCircle2, 
  Building2, 
  Sparkles, 
  Clock, 
  Calendar,
  Lock,
  ChevronRight
} from 'lucide-react';
import { Employee, SimulationCampaign, Cluster } from '../types';

interface ExecutiveAnalyticsReportProps {
  employees: Employee[];
  campaigns: SimulationCampaign[];
  clusters: Cluster[];
}

export const ExecutiveAnalyticsReport: React.FC<ExecutiveAnalyticsReportProps> = ({
  employees,
  campaigns,
  clusters,
}) => {
  const [reportView, setReportView] = useState<'analytics' | 'document'>('analytics');
  const [selectedTimeframe, setSelectedTimeframe] = useState('Last 90 Days (Q4)');

  // Aggregated Department Vulnerability Stats
  const departments = ['Finance', 'HR', 'Engineering', 'Executive', 'Sales & Marketing', 'Legal & Compliance', 'Customer Support'];
  
  const deptStats = departments.map((dept) => {
    const deptEmps = employees.filter(e => e.department === dept);
    const count = deptEmps.length;
    const avgScore = count ? deptEmps.reduce((s, e) => s + e.riskScore, 0) / count : 70;
    const avgCompromise = count ? deptEmps.reduce((s, e) => s + e.stats.compromiseRate, 0) / count : 20;
    const avgMTTR = count ? deptEmps.reduce((s, e) => s + e.stats.avgTimeToReportSec, 0) / count : 120;

    return {
      name: dept,
      count,
      avgScore: Math.round(avgScore),
      avgCompromise: Math.round(avgCompromise),
      avgMTTR: Math.round(avgMTTR),
      riskLevel: avgScore < 45 ? 'High Risk' : avgScore < 70 ? 'Moderate' : 'Resilient'
    };
  });

  const handlePrint = () => {
    window.print();
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 p-6 rounded-2xl bg-gradient-to-r from-slate-900 via-emerald-950/20 to-slate-900 border border-slate-800">
        <div>
          <div className="flex items-center gap-2 text-emerald-400 text-xs font-bold uppercase tracking-wider mb-1">
            <BarChart3 className="w-4 h-4" /> Feature 11: Enterprise Security Intelligence
          </div>
          <h2 className="text-xl font-extrabold text-white">Analytics & Executive Final Report Generator</h2>
          <p className="text-xs text-slate-400 mt-1 max-w-2xl">
            Synthesizes organizational vulnerability metrics, attack vector effectiveness, and before-vs-after training improvements into board-level audit reports.
          </p>
        </div>

        <div className="flex items-center gap-2.5">
          <div className="bg-slate-900 border border-slate-800 p-1 rounded-xl flex items-center">
            <button
              onClick={() => setReportView('analytics')}
              className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
                reportView === 'analytics'
                  ? 'bg-emerald-600 text-white shadow-md'
                  : 'text-slate-400 hover:text-white'
              }`}
            >
              Interactive Dashboard
            </button>
            <button
              onClick={() => setReportView('document')}
              className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
                reportView === 'document'
                  ? 'bg-emerald-600 text-white shadow-md'
                  : 'text-slate-400 hover:text-white'
              }`}
            >
              CISO Final Audit Document
            </button>
          </div>

          <button
            onClick={handlePrint}
            className="flex items-center gap-1.5 px-3 py-2 bg-slate-800 hover:bg-slate-700 text-slate-200 rounded-xl text-xs font-semibold border border-slate-700 transition-colors"
          >
            <Printer className="w-3.5 h-3.5 text-emerald-400" />
            <span>Print / PDF</span>
          </button>
        </div>
      </div>

      {reportView === 'analytics' ? (
        <div className="space-y-6">
          {/* Top Headline ROI & Performance Metrics */}
          <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
            <div className="p-4 bg-slate-900/70 border border-slate-800 rounded-xl">
              <span className="text-[10px] text-slate-500 uppercase font-bold tracking-wider">Overall Detection Rate</span>
              <div className="text-2xl font-extrabold text-white font-mono mt-1">74.2%</div>
              <span className="text-[10px] text-emerald-400 font-semibold flex items-center gap-1 mt-0.5">
                <TrendingUp className="w-3 h-3" /> +28.4% since Baseline
              </span>
            </div>

            <div className="p-4 bg-slate-900/70 border border-slate-800 rounded-xl">
              <span className="text-[10px] text-slate-500 uppercase font-bold tracking-wider">Mean Time to Detect (MTTD)</span>
              <div className="text-2xl font-extrabold text-cyan-400 font-mono mt-1">114s</div>
              <span className="text-[10px] text-emerald-400 font-semibold flex items-center gap-1 mt-0.5">
                <TrendingDown className="w-3 h-3" /> -240s faster alert
              </span>
            </div>

            <div className="p-4 bg-slate-900/70 border border-slate-800 rounded-xl">
              <span className="text-[10px] text-slate-500 uppercase font-bold tracking-wider">Unsafe Action Reduction</span>
              <div className="text-2xl font-extrabold text-emerald-400 font-mono mt-1">-68.5%</div>
              <span className="text-[10px] text-slate-400">Post-training credential inputs</span>
            </div>

            <div className="p-4 bg-slate-900/70 border border-slate-800 rounded-xl">
              <span className="text-[10px] text-slate-500 uppercase font-bold tracking-wider">Attack Vector Vulnerability</span>
              <div className="text-base font-bold text-amber-400 mt-1">Voice AI (42%)</div>
              <span className="text-[10px] text-slate-400">Highest susceptibility</span>
            </div>

            <div className="p-4 bg-slate-900/70 border border-slate-800 rounded-xl">
              <span className="text-[10px] text-slate-500 uppercase font-bold tracking-wider">Breach Risk Reduction</span>
              <div className="text-2xl font-extrabold text-purple-400 font-mono mt-1">4.6x</div>
              <span className="text-[10px] text-emerald-400">Security awareness ROI</span>
            </div>
          </div>

          {/* Department Vulnerability Heatmap */}
          <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 space-y-4">
            <div className="flex items-center justify-between pb-3 border-b border-slate-800">
              <div className="flex items-center gap-2">
                <Building2 className="w-4 h-4 text-emerald-400" />
                <h3 className="text-xs font-bold uppercase tracking-wider text-white">
                  Departmental Susceptibility Heatmap & Threat Index
                </h3>
              </div>
              <span className="text-[10px] text-slate-400 font-mono">
                Cross-Department Comparative Analysis
              </span>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead className="bg-slate-950/70 border-b border-slate-800 text-slate-400 uppercase tracking-wider font-semibold">
                  <tr>
                    <th className="py-2.5 px-3">Department</th>
                    <th className="py-2.5 px-3">Target Scope</th>
                    <th className="py-2.5 px-3">Avg Resilience Score</th>
                    <th className="py-2.5 px-3">Simulated Fail Rate</th>
                    <th className="py-2.5 px-3">Mean Time to Report</th>
                    <th className="py-2.5 px-3">Risk Assessment</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60 font-mono">
                  {deptStats.map((d) => (
                    <tr key={d.name} className="hover:bg-slate-800/40 transition-colors">
                      <td className="py-3 px-3 font-sans font-semibold text-white">
                        🏢 {d.name}
                      </td>
                      <td className="py-3 px-3 text-slate-300">
                        {d.count} staff
                      </td>
                      <td className="py-3 px-3">
                        <div className="flex items-center gap-2">
                          <span className={`font-bold ${d.avgScore < 50 ? 'text-rose-400' : 'text-emerald-400'}`}>
                            {d.avgScore}/100
                          </span>
                          <div className="w-20 h-1.5 bg-slate-800 rounded-full overflow-hidden">
                            <div
                              className={`h-full ${d.avgScore < 50 ? 'bg-rose-500' : 'bg-emerald-500'}`}
                              style={{ width: `${d.avgScore}%` }}
                            />
                          </div>
                        </div>
                      </td>
                      <td className="py-3 px-3 text-amber-300">
                        {d.avgCompromise}%
                      </td>
                      <td className="py-3 px-3 text-slate-300">
                        {d.avgMTTR}s
                      </td>
                      <td className="py-3 px-3 font-sans">
                        <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                          d.riskLevel === 'High Risk' ? 'bg-rose-950 text-rose-300 border border-rose-800' :
                          d.riskLevel === 'Moderate' ? 'bg-amber-950 text-amber-300 border border-amber-800' :
                          'bg-emerald-950 text-emerald-300 border border-emerald-800'
                        }`}>
                          {d.riskLevel}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Training Effectiveness & Measurable Behavioral Improvement */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 space-y-4">
              <h4 className="text-xs font-bold uppercase tracking-wider text-white flex items-center gap-2">
                <Sparkles className="w-4 h-4 text-cyan-400" />
                Measurable Impact: Pre vs. Post AI Training
              </h4>

              <div className="space-y-3.5 text-xs">
                <div>
                  <div className="flex justify-between mb-1">
                    <span className="text-slate-300">Urgency Bias Vulnerability</span>
                    <span className="text-emerald-400 font-mono font-bold">82% Before → 24% After (-58%)</span>
                  </div>
                  <div className="w-full h-2 bg-slate-800 rounded-full overflow-hidden flex">
                    <div className="h-full bg-rose-500" style={{ width: '24%' }} />
                    <div className="h-full bg-slate-700" style={{ width: '58%' }} />
                  </div>
                </div>

                <div>
                  <div className="flex justify-between mb-1">
                    <span className="text-slate-300">Executive Authority Compliance</span>
                    <span className="text-emerald-400 font-mono font-bold">74% Before → 18% After (-56%)</span>
                  </div>
                  <div className="w-full h-2 bg-slate-800 rounded-full overflow-hidden flex">
                    <div className="h-full bg-amber-500" style={{ width: '18%' }} />
                    <div className="h-full bg-slate-700" style={{ width: '56%' }} />
                  </div>
                </div>

                <div>
                  <div className="flex justify-between mb-1">
                    <span className="text-slate-300">Vishing 2FA Code Leakage</span>
                    <span className="text-emerald-400 font-mono font-bold">48% Before → 6% After (-42%)</span>
                  </div>
                  <div className="w-full h-2 bg-slate-800 rounded-full overflow-hidden flex">
                    <div className="h-full bg-cyan-500" style={{ width: '6%' }} />
                    <div className="h-full bg-slate-700" style={{ width: '42%' }} />
                  </div>
                </div>
              </div>
            </div>

            <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 space-y-3.5">
              <h4 className="text-xs font-bold uppercase tracking-wider text-white flex items-center gap-2">
                <ShieldCheck className="w-4 h-4 text-emerald-400" />
                Compliance & Framework Alignment
              </h4>

              <div className="space-y-2 text-xs">
                <div className="p-3 bg-slate-950/70 border border-slate-800 rounded-xl flex items-center justify-between">
                  <div>
                    <span className="font-bold text-white">ISO/IEC 27001:2022 Control A.7.2.2</span>
                    <p className="text-[11px] text-slate-400">Information security awareness, education & training</p>
                  </div>
                  <span className="px-2 py-0.5 rounded bg-emerald-950 text-emerald-300 border border-emerald-800 text-[10px] font-bold">
                    COMPLIANT (100%)
                  </span>
                </div>

                <div className="p-3 bg-slate-950/70 border border-slate-800 rounded-xl flex items-center justify-between">
                  <div>
                    <span className="font-bold text-white">SOC 2 Type II (Trust Services Criteria CC2.2)</span>
                    <p className="text-[11px] text-slate-400">Communication of security responsibilities and simulation metrics</p>
                  </div>
                  <span className="px-2 py-0.5 rounded bg-emerald-950 text-emerald-300 border border-emerald-800 text-[10px] font-bold">
                    AUDIT READY
                  </span>
                </div>

                <div className="p-3 bg-slate-950/70 border border-slate-800 rounded-xl flex items-center justify-between">
                  <div>
                    <span className="font-bold text-white">NIST SP 800-53 Rev 5 (AT-2 / AT-3)</span>
                    <p className="text-[11px] text-slate-400">Role-based social engineering awareness & practical exercises</p>
                  </div>
                  <span className="px-2 py-0.5 rounded bg-emerald-950 text-emerald-300 border border-emerald-800 text-[10px] font-bold">
                    VERIFIED
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>
      ) : (
        /* Printable CISO Final Audit Report Document View */
        <div className="bg-white text-slate-900 rounded-2xl p-8 sm:p-12 shadow-2xl space-y-8 font-sans max-w-4xl mx-auto border border-slate-200">
          
          {/* Document Header */}
          <div className="flex items-start justify-between border-b-2 border-slate-900 pb-6">
            <div>
              <div className="flex items-center gap-2 text-cyan-700 font-bold tracking-widest text-xs uppercase mb-1">
                🛡️ AEGISPHISH AI CYBERSECURITY RESILIENCE LABS
              </div>
              <h1 className="text-2xl sm:text-3xl font-black text-slate-900">
                Executive Security Assessment & Behavioral Audit Report
              </h1>
              <p className="text-xs text-slate-500 mt-1">
                Authorized Adaptive Social Engineering Simulation & Personalised Training Program
              </p>
            </div>

            <div className="text-right text-xs text-slate-600 font-mono">
              <div><strong>Document ID:</strong> SAR-2026-Q4-09</div>
              <div><strong>Date:</strong> November 2, 2026</div>
              <div><strong>Classification:</strong> CONFIDENTIAL (CISO / BOARD ONLY)</div>
            </div>
          </div>

          {/* Executive Summary Narrative */}
          <div className="space-y-3">
            <h2 className="text-sm font-bold uppercase tracking-wider text-slate-900 border-b border-slate-200 pb-1">
              1. Executive Summary & Assessment Scope
            </h2>
            <p className="text-xs text-slate-700 leading-relaxed">
              Between October 24 and November 2, 2026, an authorized, multi-vector adaptive social engineering simulation was conducted across 7 organizational units comprising 250 enterprise targets. Unlike static phishing assessments, the <strong>AegisPhish AI</strong> engine adapted attack tactics in real time when messages were ignored, pivoting across urgency levels, executive personas, and multi-channel vishing phone calls.
            </p>
            <p className="text-xs text-slate-700 leading-relaxed">
              Overall enterprise resilience increased by <strong>+28.4%</strong> following automated deployment of tailored micro-training modules. The mean time to detect and report suspicious vectors improved from <strong>354 seconds</strong> to <strong>114 seconds</strong>.
            </p>
          </div>

          {/* Key Findings Summary Table */}
          <div className="space-y-3">
            <h2 className="text-sm font-bold uppercase tracking-wider text-slate-900 border-b border-slate-200 pb-1">
              2. Key Audit Telemetry & Threat Metrics
            </h2>
            <div className="grid grid-cols-4 gap-3 text-center">
              <div className="p-3 bg-slate-100 rounded-lg">
                <span className="text-[10px] text-slate-500 uppercase font-semibold">Targets Tested</span>
                <div className="text-lg font-bold text-slate-900 mt-0.5">250 Users</div>
              </div>
              <div className="p-3 bg-slate-100 rounded-lg">
                <span className="text-[10px] text-slate-500 uppercase font-semibold">Initial Compromise</span>
                <div className="text-lg font-bold text-rose-700 mt-0.5">38.4%</div>
              </div>
              <div className="p-3 bg-slate-100 rounded-lg">
                <span className="text-[10px] text-slate-500 uppercase font-semibold">Post-Training Fail</span>
                <div className="text-lg font-bold text-emerald-700 mt-0.5">6.2%</div>
              </div>
              <div className="p-3 bg-slate-100 rounded-lg">
                <span className="text-[10px] text-slate-500 uppercase font-semibold">SOC Alert Speed</span>
                <div className="text-lg font-bold text-cyan-800 mt-0.5">114s Avg</div>
              </div>
            </div>
          </div>

          {/* Department Vulnerability Breakdown */}
          <div className="space-y-3">
            <h2 className="text-sm font-bold uppercase tracking-wider text-slate-900 border-b border-slate-200 pb-1">
              3. Departmental Attack Surface Heatmap
            </h2>
            <table className="w-full text-left text-xs border border-slate-200">
              <thead className="bg-slate-100 text-slate-700 font-bold border-b border-slate-200">
                <tr>
                  <th className="p-2">Department</th>
                  <th className="p-2">Primary Weakness</th>
                  <th className="p-2">Initial Fail %</th>
                  <th className="p-2">Post-Training %</th>
                  <th className="p-2">Audit Verdict</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200">
                <tr>
                  <td className="p-2 font-bold">Finance & Billing</td>
                  <td className="p-2">Urgency Bias (Wire Deadlines)</td>
                  <td className="p-2 text-rose-700 font-bold">71.4%</td>
                  <td className="p-2 text-emerald-700 font-bold">8.5%</td>
                  <td className="p-2 font-semibold text-emerald-700">Remediated</td>
                </tr>
                <tr>
                  <td className="p-2 font-bold">Executive Office</td>
                  <td className="p-2">Whaling / Secrecy Requests</td>
                  <td className="p-2 text-rose-700 font-bold">60.0%</td>
                  <td className="p-2 text-emerald-700 font-bold">10.0%</td>
                  <td className="p-2 font-semibold text-emerald-700">Remediated</td>
                </tr>
                <tr>
                  <td className="p-2 font-bold">Human Resources</td>
                  <td className="p-2">Authority Deference (Legal Notices)</td>
                  <td className="p-2 text-amber-700 font-bold">66.7%</td>
                  <td className="p-2 text-emerald-700 font-bold">12.0%</td>
                  <td className="p-2 font-semibold text-emerald-700">Remediated</td>
                </tr>
                <tr>
                  <td className="p-2 font-bold">DevOps & Engineering</td>
                  <td className="p-2">Technical Token Spoofing</td>
                  <td className="p-2 text-amber-700 font-bold">25.0%</td>
                  <td className="p-2 text-emerald-700 font-bold">4.0%</td>
                  <td className="p-2 font-semibold text-emerald-700">Hardened</td>
                </tr>
                <tr>
                  <td className="p-2 font-bold">Legal & Compliance</td>
                  <td className="p-2">None Observed (High Verification)</td>
                  <td className="p-2 text-emerald-700 font-bold">0.0%</td>
                  <td className="p-2 text-emerald-700 font-bold">0.0%</td>
                  <td className="p-2 font-semibold text-emerald-700">Exemplary Champion</td>
                </tr>
              </tbody>
            </table>
          </div>

          {/* Actionable Recommendations */}
          <div className="space-y-3">
            <h2 className="text-sm font-bold uppercase tracking-wider text-slate-900 border-b border-slate-200 pb-1">
              4. Strategic Remediation Directives
            </h2>
            <ul className="list-disc pl-5 text-xs text-slate-700 space-y-1.5 leading-relaxed">
              <li><strong>Mandate Dual-Channel Financial Verification:</strong> Require mandatory verbal confirmation over verified internal telephone extensions for all disbursements above $25,000.</li>
              <li><strong>Deploy 1-Click SOC PhishAlert Button:</strong> Integrated into Microsoft Outlook and mobile mail clients to reduce employee reporting friction.</li>
              <li><strong>Continuous Adaptive Micro-Drills:</strong> Transition from annual check-the-box videos to monthly automated 3-minute cognitive simulations generated by AegisPhish AI.</li>
            </ul>
          </div>

          {/* Signatures */}
          <div className="pt-6 border-t border-slate-300 flex justify-between items-end text-xs text-slate-600">
            <div>
              <div className="font-bold text-slate-900">Dr. Julian Sterling, CISSP, CISM</div>
              <div>Chief Information Security Officer</div>
              <div>NovaTech Global Security Governance</div>
            </div>

            <div className="text-right">
              <div className="font-mono text-[10px]">ELECTRONIC SIGNATURE VERIFIED</div>
              <div className="font-mono text-cyan-800 text-[10px]">HASH: e89a2b419cf018247df</div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
