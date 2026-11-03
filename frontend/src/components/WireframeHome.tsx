import React from 'react';
import { 
  FileText, 
  PlusCircle, 
  ShieldCheck, 
  ArrowUpRight, 
  Terminal, 
  ShieldAlert, 
  Zap,
  Activity,
  Layers,
  ChevronRight
} from 'lucide-react';

interface WireframeHomeProps {
  onNavigate: (viewId: string) => void;
  pastRequestsCount: number;
}

export const WireframeHome: React.FC<WireframeHomeProps> = ({
  onNavigate,
  pastRequestsCount,
}) => {
  return (
    <div className="space-y-10 py-2">
      
      {/* Editorial Asymmetric Header Masthead */}
      <div className="border-b border-[#ded9cc] dark:border-white/[0.08] pb-6">
        <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
          <div className="space-y-2 max-w-2xl">
            <div className="flex items-center gap-2 font-mono text-[11px] tracking-widest uppercase text-[#737067] dark:text-[#888d9c]">
              <span className="w-2 h-0.5 bg-petrol-600 dark:bg-petrol-400 inline-block" />
              <span>Directive SEC-OPS-2026 // Simulation Framework</span>
            </div>

            <h1 className="text-2xl sm:text-4xl font-extrabold tracking-tight text-[#18191c] dark:text-[#edebe6] leading-tight">
              Adaptive Social Engineering Simulation & Defense
            </h1>

            <p className="text-sm text-[#5f636f] dark:text-[#9ea3b1] leading-relaxed pt-1">
              Autonomous cognitive attack simulations designed to measure employee susceptibility across urgent wire transfers, executive impersonation, and conversational voice vishing.
            </p>
          </div>

          {/* System Telemetry Metadata */}
          <div className="hidden lg:flex flex-col items-end gap-1 font-mono text-[11px] text-[#78756c] dark:text-[#7f8493] border-l border-[#ded9cc] dark:border-white/[0.08] pl-5">
            <div>ENGINE: <span className="text-[#18191c] dark:text-[#edebe6] font-semibold">ADAPTIVE-LLM-V4</span></div>
            <div>STATUS: <span className="text-sage-700 dark:text-sage-400 font-semibold">STANDBY / ARMED</span></div>
            <div>GATEWAY: <span className="text-[#18191c] dark:text-[#edebe6] font-semibold">RAZORPAY 256-BIT</span></div>
          </div>
        </div>
      </div>

      {/* Break Robotic Symmetry: Asymmetric 12-Column Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5 items-stretch">
        
        {/* Featured Left Card (7 Cols): Primary Core Action - Request a New Test */}
        <div 
          onClick={() => onNavigate('new-request')}
          className="lg:col-span-7 cyber-card p-6 sm:p-7 rounded-md cursor-pointer group flex flex-col justify-between border active:scale-[0.98] transition-all duration-200 ease-out relative overflow-hidden"
        >
          <div className="space-y-5">
            <div className="flex items-center justify-between">
              <span className="font-mono text-[11px] tracking-wider text-petrol-700 dark:text-petrol-400 font-bold uppercase bg-petrol-50 dark:bg-petrol-900/30 px-2 py-0.5 border border-petrol-200 dark:border-petrol-800 rounded-sm">
                Primary Operational Vector
              </span>
              <span className="text-xs font-mono text-[#78756c] dark:text-[#7a7f8d]">
                Step 01 / Ingestion
              </span>
            </div>

            <div>
              <h2 className="text-xl sm:text-2xl font-bold tracking-tight text-[#18191c] dark:text-[#edebe6] group-hover:text-petrol-700 dark:group-hover:text-petrol-400 transition-colors">
                Request a New Security Assessment
              </h2>
              <p className="text-xs sm:text-sm text-[#5f636f] dark:text-[#9ea3b1] mt-2 leading-relaxed">
                Ingest your employee roster with corporate emails and phone numbers. Configure targeted attack parameters across adaptive spear-phishing and conversational voice vishing drills, secured via Razorpay authorization.
              </p>
            </div>

            {/* Scope Feature Ledger */}
            <div className="grid grid-cols-2 gap-3 pt-2">
              <div className="p-3 bg-[#edebe4]/60 dark:bg-[#1a1c22] border border-[#ded9cc] dark:border-white/[0.06] rounded-sm">
                <span className="text-[10px] uppercase font-mono tracking-wider text-[#7e7b72] dark:text-[#7d8291] block">Attack Vectors</span>
                <span className="text-xs font-semibold text-[#18191c] dark:text-[#edebe6] mt-0.5 block">Email Phish + AI Vishing</span>
              </div>
              <div className="p-3 bg-[#edebe4]/60 dark:bg-[#1a1c22] border border-[#ded9cc] dark:border-white/[0.06] rounded-sm">
                <span className="text-[10px] uppercase font-mono tracking-wider text-[#7e7b72] dark:text-[#7d8291] block">Authorization</span>
                <span className="text-xs font-semibold text-[#18191c] dark:text-[#edebe6] mt-0.5 block">Instant Razorpay Settlement</span>
              </div>
            </div>
          </div>

          <div className="pt-6 mt-6 border-t border-[#ded9cc] dark:border-white/[0.08] flex items-center justify-between">
            <span className="text-xs font-bold text-[#18191c] dark:text-[#edebe6] group-hover:text-petrol-600 dark:group-hover:text-petrol-400 transition-colors flex items-center gap-1.5">
              <span>Initialize Cohort Assessment</span>
              <ArrowUpRight className="w-4 h-4 group-hover:translate-x-0.5 group-hover:-translate-y-0.5 transition-transform" />
            </span>
            <span className="text-xs font-mono text-petrol-700 dark:text-petrol-400 font-semibold">
              ₹499 / Seat
            </span>
          </div>
        </div>

        {/* Right Stacked Column (5 Cols): Secondary Actions */}
        <div className="lg:col-span-5 flex flex-col gap-5 justify-between">
          
          {/* Card 2: View Past Requests */}
          <div 
            onClick={() => onNavigate('past-requests')}
            className="cyber-card p-5 sm:p-6 rounded-md cursor-pointer group flex flex-col justify-between border active:scale-[0.98] transition-all duration-200 ease-out flex-1"
          >
            <div>
              <div className="flex items-center justify-between pb-2">
                <span className="font-mono text-[10px] uppercase tracking-wider text-[#7e7b72] dark:text-[#7d8291]">
                  Telemetry Records
                </span>
                <span className="text-[11px] font-mono font-bold text-[#18191c] dark:text-[#edebe6]">
                  {pastRequestsCount} Archived
                </span>
              </div>

              <h3 className="text-base font-bold text-[#18191c] dark:text-[#edebe6] group-hover:text-petrol-700 dark:group-hover:text-petrol-400 transition-colors">
                View Past Requests
              </h3>
              <p className="text-xs text-[#5f636f] dark:text-[#9ea3b1] mt-1.5 leading-relaxed">
                Review historical audit commissions, inspect detailed employee reaction reports, listen to synthesized vishing call recordings, and query the AI Behavioral Analyst.
              </p>
            </div>

            <div className="pt-4 mt-3 border-t border-[#ded9cc] dark:border-white/[0.08] flex items-center justify-between text-xs font-semibold text-[#18191c] dark:text-[#edebe6]">
              <span>Access Audit Logs</span>
              <ChevronRight className="w-4 h-4 text-[#7e7b72] group-hover:translate-x-1 transition-transform" />
            </div>
          </div>

          {/* Card 3: Protection against Cyber Attacks */}
          <div 
            onClick={() => onNavigate('protection')}
            className="cyber-card p-5 sm:p-6 rounded-md cursor-pointer group flex flex-col justify-between border active:scale-[0.98] transition-all duration-200 ease-out flex-1"
          >
            <div>
              <div className="flex items-center justify-between pb-2">
                <span className="font-mono text-[10px] uppercase tracking-wider text-[#7e7b72] dark:text-[#7d8291]">
                  Playbooks & Directives
                </span>
                <span className="text-[11px] font-mono text-sage-700 dark:text-sage-400 font-semibold">
                  Policy v3.1
                </span>
              </div>

              <h3 className="text-base font-bold text-[#18191c] dark:text-[#edebe6] group-hover:text-petrol-700 dark:group-hover:text-petrol-400 transition-colors">
                Protection against Cyber Attacks
              </h3>
              <p className="text-xs text-[#5f636f] dark:text-[#9ea3b1] mt-1.5 leading-relaxed">
                Workforce defensive protocols: 30-Second Cognitive Pause, dual-channel verification for payment approvals, and direct integration with 1-click SOC reporting.
              </p>
            </div>

            <div className="pt-4 mt-3 border-t border-[#ded9cc] dark:border-white/[0.08] flex items-center justify-between text-xs font-semibold text-[#18191c] dark:text-[#edebe6]">
              <span>Review Defense Directives</span>
              <ChevronRight className="w-4 h-4 text-[#7e7b72] group-hover:translate-x-1 transition-transform" />
            </div>
          </div>
        </div>
      </div>

      {/* Editorial Metric Strip: Clean, High-Fidelity Ledger Layout */}
      <div className="pt-2">
        <div className="flex items-center justify-between pb-3">
          <span className="text-[11px] font-mono tracking-widest uppercase text-[#737067] dark:text-[#888d9c]">
            Benchmark Telemetry Across Ingested Cohorts
          </span>
          <span className="text-[11px] font-mono text-[#8a867c] dark:text-[#747885]">
            N=184 AUDITED SESSIONS
          </span>
        </div>

        <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
          
          <div className="cyber-card p-4 rounded-sm border">
            <span className="text-[10px] font-mono uppercase tracking-wider text-[#7e7b72] dark:text-[#7d8291] block">
              Mean Detection Rate
            </span>
            <div className="text-2xl font-bold font-mono text-[#18191c] dark:text-[#edebe6] mt-1 tracking-tight">
              74.2%
            </div>
            <div className="flex items-center gap-1 text-[11px] text-sage-700 dark:text-sage-400 mt-1 font-mono">
              <span>↑ +28.4%</span>
              <span className="text-[#868378] dark:text-[#6a6f7b]">post-remediation</span>
            </div>
          </div>

          <div className="cyber-card p-4 rounded-sm border">
            <span className="text-[10px] font-mono uppercase tracking-wider text-[#7e7b72] dark:text-[#7d8291] block">
              Mean Time to Report
            </span>
            <div className="text-2xl font-bold font-mono text-[#18191c] dark:text-[#edebe6] mt-1 tracking-tight">
              114s
            </div>
            <div className="text-[11px] text-[#6c707d] dark:text-[#8c919f] mt-1 font-mono">
              Target threshold &lt; 180s
            </div>
          </div>

          <div className="cyber-card p-4 rounded-sm border">
            <span className="text-[10px] font-mono uppercase tracking-wider text-[#7e7b72] dark:text-[#7d8291] block">
              Compromise Vulnerability
            </span>
            <div className="text-2xl font-bold font-mono text-crimson-600 dark:text-crimson-400 mt-1 tracking-tight">
              14.5%
            </div>
            <div className="text-[11px] text-sage-700 dark:text-sage-400 mt-1 font-mono">
              Down from 48.0% baseline
            </div>
          </div>

          <div className="cyber-card p-4 rounded-sm border">
            <span className="text-[10px] font-mono uppercase tracking-wider text-[#7e7b72] dark:text-[#7d8291] block">
              Dual-Vector Coverage
            </span>
            <div className="text-2xl font-bold font-mono text-petrol-700 dark:text-petrol-400 mt-1 tracking-tight">
              100%
            </div>
            <div className="text-[11px] text-[#6c707d] dark:text-[#8c919f] mt-1 font-mono">
              Email payloads + Audio vishing
            </div>
          </div>

        </div>
      </div>
    </div>
  );
};
