import React from 'react';
import { 
  ShieldCheck, 
  ArrowLeft, 
  Lock, 
  PhoneCall, 
  Mail, 
  AlertTriangle, 
  CheckCircle2, 
  HelpCircle,
  Clock,
  Sparkles
} from 'lucide-react';

interface ProtectionGuideViewProps {
  onBack: () => void;
  onRequestTest: () => void;
}

export const ProtectionGuideView: React.FC<ProtectionGuideViewProps> = ({
  onBack,
  onRequestTest,
}) => {
  return (
    <div className="max-w-4xl mx-auto space-y-6 py-4">
      
      {/* Header */}
      <div className="flex items-center justify-between pb-2 border-b border-slate-200 dark:border-slate-800">
        <div className="flex items-center gap-3">
          <button
            onClick={onBack}
            className="p-2 rounded-xl bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-300 transition-colors"
          >
            <ArrowLeft className="w-4 h-4" />
          </button>
          <div>
            <span className="text-[11px] font-bold uppercase tracking-wider text-indigo-600 dark:text-indigo-400">
              Workforce Defense Protocols
            </span>
            <h2 className="text-xl sm:text-2xl font-black text-slate-900 dark:text-white">
              Protection against Cyber Attacks
            </h2>
          </div>
        </div>

        <button
          onClick={onRequestTest}
          className="px-4 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white font-bold text-xs shadow-md shadow-emerald-600/20 transition-all cursor-pointer"
        >
          <span>Request New Test</span>
        </button>
      </div>

      {/* Guide Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        
        {/* Rule 1: The 30-Second Breath Rule */}
        <div className="cyber-card p-6 rounded-3xl space-y-3">
          <div className="w-10 h-10 rounded-2xl bg-amber-500/10 dark:bg-amber-500/20 text-amber-600 dark:text-amber-400 flex items-center justify-center font-bold">
            <Clock className="w-5 h-5" />
          </div>
          <h3 className="text-base font-bold text-slate-900 dark:text-white">
            1. The "30-Second Pause" Rule
          </h3>
          <p className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed">
            Attackers rely on synthetic urgency (e.g. "Do this within 90 minutes or your account is suspended") to trigger panic. Whenever you feel rushed, stop for 30 seconds and inspect the sender domain carefully.
          </p>
        </div>

        {/* Rule 2: Out-of-Band Financial Verification */}
        <div className="cyber-card p-6 rounded-3xl space-y-3">
          <div className="w-10 h-10 rounded-2xl bg-emerald-500/10 dark:bg-emerald-500/20 text-emerald-600 dark:text-emerald-400 flex items-center justify-center font-bold">
            <Lock className="w-5 h-5" />
          </div>
          <h3 className="text-base font-bold text-slate-900 dark:text-white">
            2. Dual-Channel Financial Verification
          </h3>
          <p className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed">
            Never authorize wire transfers or bank account changes requested via email or SMS alone. Always verbally confirm using a pre-verified corporate telephone extension from the company intranet.
          </p>
        </div>

        {/* Rule 3: Handling High-Pressure Callers (Vishing) */}
        <div className="cyber-card p-6 rounded-3xl space-y-3">
          <div className="w-10 h-10 rounded-2xl bg-rose-500/10 dark:bg-rose-500/20 text-rose-600 dark:text-rose-400 flex items-center justify-center font-bold">
            <PhoneCall className="w-5 h-5" />
          </div>
          <h3 className="text-base font-bold text-slate-900 dark:text-white">
            3. Vishing & Voice AI Caller Defense
          </h3>
          <p className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed">
            Legitimate IT teams will NEVER ask you to read out 6-digit MFA one-time passcodes over an inbound call. If pressed, politely challenge for an internal ticket ID and hang up immediately.
          </p>
        </div>

        {/* Rule 4: Domain Typosquatting Inspection */}
        <div className="cyber-card p-6 rounded-3xl space-y-3">
          <div className="w-10 h-10 rounded-2xl bg-cyan-500/10 dark:bg-cyan-500/20 text-cyan-600 dark:text-cyan-400 flex items-center justify-center font-bold">
            <Mail className="w-5 h-5" />
          </div>
          <h3 className="text-base font-bold text-slate-900 dark:text-white">
            4. Spotting Typosquatting & Fake Subdomains
          </h3>
          <p className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed">
            Examine the exact domain after the @ sign. Attackers use lookalikes such as <code>novatech-portal-exec.com</code> instead of the legitimate <code>novatech-corp.com</code>.
          </p>
        </div>
      </div>

      {/* Incident Reporting Directive */}
      <div className="cyber-card p-6 rounded-3xl border-2 border-cyan-500/30 space-y-3 bg-cyan-50/50 dark:bg-cyan-950/20">
        <div className="flex items-center gap-2 font-bold text-cyan-800 dark:text-cyan-300 text-sm">
          <ShieldCheck className="w-5 h-5" />
          <span>The 1-Click SOC PhishAlert Button</span>
        </div>
        <p className="text-xs text-slate-600 dark:text-slate-300 leading-relaxed">
          If you receive any suspicious communication, do not click links or reply. Click the <strong>PhishAlert</strong> button located in your Outlook or Gmail client ribbon to immediately quarantine the payload and notify our automated SOC response team.
        </p>
      </div>
    </div>
  );
};
