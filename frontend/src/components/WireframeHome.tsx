import React from 'react';
import { 
  FileText, 
  PlusCircle, 
  ShieldCheck, 
  ArrowRight, 
  ShieldAlert, 
  Users, 
  Activity, 
  CheckCircle2, 
  Clock,
  Sparkles,
  Zap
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
    <div className="space-y-8 py-4">
      
      {/* Hero Section matching Image 2: "Social Engineering Simulation for your Company" */}
      <div className="text-center max-w-3xl mx-auto space-y-4 pt-4">
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full text-xs font-bold bg-cyan-500/10 dark:bg-cyan-500/20 text-cyan-700 dark:text-cyan-300 border border-cyan-500/30">
          <Sparkles className="w-3.5 h-3.5 text-cyan-600 dark:text-cyan-400" />
          <span>Automated Behavioral Assessment Engine</span>
        </div>

        <h1 className="text-3xl sm:text-5xl font-black text-slate-900 dark:text-white tracking-tight leading-tight">
          Social Engineering Simulation <br className="hidden sm:inline" />
          <span className="bg-gradient-to-r from-cyan-600 via-sky-500 to-indigo-600 dark:from-cyan-400 dark:via-sky-300 dark:to-indigo-300 bg-clip-text text-transparent">
            for your Company
          </span>
        </h1>

        <p className="text-sm sm:text-base text-slate-600 dark:text-slate-300 leading-relaxed max-w-2xl mx-auto">
          Test and train your workforce against adaptive spear-phishing emails and AI voice vishing calls. Measure vulnerability, identify weak areas, and verify measurable resilience.
        </p>
      </div>

      {/* The 3 Core Actions from the Hand-drawn Wireframe (Image 2) */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 max-w-5xl mx-auto pt-2">
        
        {/* Card 1: View past requests */}
        <div
          onClick={() => onNavigate('past-requests')}
          className="cyber-card p-6 sm:p-7 rounded-3xl cursor-pointer group flex flex-col justify-between border-2 hover:border-cyan-500/60 transition-all duration-300 hover:scale-[1.02] shadow-lg relative overflow-hidden"
        >
          <div className="space-y-4">
            <div className="w-12 h-12 rounded-2xl bg-cyan-500/10 dark:bg-cyan-500/20 text-cyan-600 dark:text-cyan-400 flex items-center justify-center border border-cyan-500/30 shadow-sm group-hover:scale-110 transition-transform">
              <FileText className="w-6 h-6" />
            </div>

            <div>
              <h3 className="text-lg font-bold text-slate-900 dark:text-white group-hover:text-cyan-600 dark:group-hover:text-cyan-300 transition-colors">
                View Past Requests
              </h3>
              <p className="text-xs text-slate-500 dark:text-slate-400 mt-1.5 leading-relaxed">
                Inspect historical simulation campaigns, detailed reports, call recordings, sent emails, and chat with the AI assistant.
              </p>
            </div>
          </div>

          <div className="pt-6 mt-4 border-t border-slate-200 dark:border-slate-800 flex items-center justify-between text-xs font-bold text-cyan-600 dark:text-cyan-400">
            <span>{pastRequestsCount} Recorded Assessments</span>
            <ArrowRight className="w-4 h-4 group-hover:translate-x-1.5 transition-transform" />
          </div>
        </div>

        {/* Card 2: Request a new test */}
        <div
          onClick={() => onNavigate('new-request')}
          className="cyber-card p-6 sm:p-7 rounded-3xl cursor-pointer group flex flex-col justify-between border-2 hover:border-emerald-500/60 transition-all duration-300 hover:scale-[1.02] shadow-lg relative overflow-hidden"
        >
          <div className="space-y-4">
            <div className="w-12 h-12 rounded-2xl bg-emerald-500/10 dark:bg-emerald-500/20 text-emerald-600 dark:text-emerald-400 flex items-center justify-center border border-emerald-500/30 shadow-sm group-hover:scale-110 transition-transform">
              <PlusCircle className="w-6 h-6" />
            </div>

            <div>
              <h3 className="text-lg font-bold text-slate-900 dark:text-white group-hover:text-emerald-600 dark:group-hover:text-emerald-300 transition-colors">
                Request a New Test
              </h3>
              <p className="text-xs text-slate-500 dark:text-slate-400 mt-1.5 leading-relaxed">
                Upload your employee list (Email & Phone No.), select attack parameters, and launch an authorized security assessment via Razorpay.
              </p>
            </div>
          </div>

          <div className="pt-6 mt-4 border-t border-slate-200 dark:border-slate-800 flex items-center justify-between text-xs font-bold text-emerald-600 dark:text-emerald-400">
            <span>Upload Employee Data & Pay</span>
            <ArrowRight className="w-4 h-4 group-hover:translate-x-1.5 transition-transform" />
          </div>
        </div>

        {/* Card 3: Protection against Cyber Attacks */}
        <div
          onClick={() => onNavigate('protection')}
          className="cyber-card p-6 sm:p-7 rounded-3xl cursor-pointer group flex flex-col justify-between border-2 hover:border-indigo-500/60 transition-all duration-300 hover:scale-[1.02] shadow-lg relative overflow-hidden"
        >
          <div className="space-y-4">
            <div className="w-12 h-12 rounded-2xl bg-indigo-500/10 dark:bg-indigo-500/20 text-indigo-600 dark:text-indigo-400 flex items-center justify-center border border-indigo-500/30 shadow-sm group-hover:scale-110 transition-transform">
              <ShieldCheck className="w-6 h-6" />
            </div>

            <div>
              <h3 className="text-lg font-bold text-slate-900 dark:text-white group-hover:text-indigo-600 dark:group-hover:text-indigo-300 transition-colors">
                Protection against Cyber Attacks
              </h3>
              <p className="text-xs text-slate-500 dark:text-slate-400 mt-1.5 leading-relaxed">
                Empower your workforce with tailored micro-training, policy verification scripts, vishing defense tactics, and detection checklists.
              </p>
            </div>
          </div>

          <div className="pt-6 mt-4 border-t border-slate-200 dark:border-slate-800 flex items-center justify-between text-xs font-bold text-indigo-600 dark:text-indigo-400">
            <span>Security Awareness Guide</span>
            <ArrowRight className="w-4 h-4 group-hover:translate-x-1.5 transition-transform" />
          </div>
        </div>
      </div>

      {/* Quick Statistics Strip */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 max-w-5xl mx-auto pt-4">
        <div className="cyber-card p-4 rounded-2xl text-center">
          <span className="text-[10px] font-bold uppercase tracking-wider text-slate-500">Overall Detection Rate</span>
          <div className="text-2xl font-black text-cyan-600 dark:text-cyan-400 font-mono mt-1">74.2%</div>
          <span className="text-[10px] text-emerald-600 dark:text-emerald-400 font-semibold">+28% post-training</span>
        </div>

        <div className="cyber-card p-4 rounded-2xl text-center">
          <span className="text-[10px] font-bold uppercase tracking-wider text-slate-500">Mean Time to Report</span>
          <div className="text-2xl font-black text-indigo-600 dark:text-indigo-400 font-mono mt-1">114s</div>
          <span className="text-[10px] text-slate-500">Fast SOC notification</span>
        </div>

        <div className="cyber-card p-4 rounded-2xl text-center">
          <span className="text-[10px] font-bold uppercase tracking-wider text-slate-500">Unsafe Action Rate</span>
          <div className="text-2xl font-black text-rose-600 dark:text-rose-400 font-mono mt-1">14.5%</div>
          <span className="text-[10px] text-emerald-600 dark:text-emerald-400 font-semibold">Down from 48%</span>
        </div>

        <div className="cyber-card p-4 rounded-2xl text-center">
          <span className="text-[10px] font-bold uppercase tracking-wider text-slate-500">Simulations Executed</span>
          <div className="text-2xl font-black text-amber-600 dark:text-amber-400 font-mono mt-1">180+</div>
          <span className="text-[10px] text-slate-500">Email & Voice Vishing</span>
        </div>
      </div>
    </div>
  );
};
