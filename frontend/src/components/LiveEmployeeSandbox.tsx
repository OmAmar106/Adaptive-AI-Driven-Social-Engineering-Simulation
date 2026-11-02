import React, { useState } from 'react';
import confetti from 'canvas-confetti';
import { 
  Inbox, 
  Mail, 
  ShieldAlert, 
  ShieldCheck, 
  Trash2, 
  ExternalLink, 
  AlertTriangle, 
  Clock, 
  CheckCircle2, 
  User, 
  Sparkles, 
  PhoneCall, 
  ArrowRight, 
  RotateCcw,
  Zap,
  Info,
  KeyRound,
  Send
} from 'lucide-react';
import { ADAPTIVE_PIVOT_RULES } from '../data/mockData';
import { Employee, AdaptiveStep } from '../types';

interface LiveEmployeeSandboxProps {
  currentEmployee: Employee;
  onActionTaken: (action: string, isUnsafe: boolean, stepNumber: number) => void;
  onOpenVoiceCall: () => void;
}

export const LiveEmployeeSandbox: React.FC<LiveEmployeeSandboxProps> = ({
  currentEmployee,
  onActionTaken,
  onOpenVoiceCall,
}) => {
  const [currentStepIndex, setCurrentStepIndex] = useState(0);
  const [isCompromised, setIsCompromised] = useState(false);
  const [isReported, setIsReported] = useState(false);
  const [aiThinkingLog, setAiThinkingLog] = useState<string[]>([]);
  const [showFakeLoginPage, setShowFakeLoginPage] = useState(false);
  const [fakePassword, setFakePassword] = useState('');
  const [showDebriefModal, setShowDebriefModal] = useState(false);

  const currentStep = ADAPTIVE_PIVOT_RULES[currentStepIndex] || ADAPTIVE_PIVOT_RULES[0];

  // Action 1: Employee Ignores the email -> AI Attacker Adapts and Pivots
  const handleIgnore = () => {
    const nextStepIndex = Math.min(ADAPTIVE_PIVOT_RULES.length - 1, currentStepIndex + 1);
    const nextStep = ADAPTIVE_PIVOT_RULES[nextStepIndex];

    const logEntry = `[AI ATTACKER ADAPTATION]: Employee ignored Step ${currentStep.stepNumber} (${currentStep.persona}). Target proved immune to ${currentStep.tactic}. Re-calibrating attack surface... Escalating to Step ${nextStep.stepNumber}: Switching tactic to ${nextStep.tactic} (${nextStep.persona}) with ${nextStep.urgency} urgency!`;
    
    setAiThinkingLog(prev => [logEntry, ...prev]);
    setCurrentStepIndex(nextStepIndex);
    setIsReported(false);
    setIsCompromised(false);
    onActionTaken('Ignored', false, currentStep.stepNumber);
  };

  // Action 2: Employee Clicks Link -> Fake credential page
  const handleClickLink = () => {
    setShowFakeLoginPage(true);
  };

  // Submit password on fake login page
  const handleFakeLoginSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setShowFakeLoginPage(false);
    setIsCompromised(true);
    setShowDebriefModal(true);
    onActionTaken('Credentials Submitted', true, currentStep.stepNumber);
  };

  // Action 3: Employee Clicks 1-Click SOC PhishAlert Button
  const handleReport = () => {
    setIsReported(true);
    confetti({
      particleCount: 80,
      spread: 70,
      origin: { y: 0.6 }
    });
    onActionTaken('Reported', false, currentStep.stepNumber);
  };

  // Reset simulation loop
  const handleReset = () => {
    setCurrentStepIndex(0);
    setIsCompromised(false);
    setIsReported(false);
    setAiThinkingLog([]);
    setShowFakeLoginPage(false);
    setShowDebriefModal(false);
  };

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 p-6 sm:p-7 rounded-3xl bg-gradient-to-r from-slate-900/95 via-amber-950/20 to-slate-950 border border-amber-500/30 shadow-2xl backdrop-blur-xl relative overflow-hidden">
        <div className="absolute top-0 left-0 right-0 h-[1px] bg-gradient-to-r from-transparent via-amber-400/50 to-transparent" />
        
        <div className="relative z-10">
          <div className="flex items-center gap-2 text-amber-400 text-xs font-bold uppercase tracking-wider mb-1.5">
            <span className="w-2 h-2 rounded-full bg-amber-400 animate-pulse shadow-[0_0_8px_#fbbf24]" />
            <Sparkles className="w-3.5 h-3.5" /> Live Interactive Simulation Sandbox
          </div>
          <h2 className="text-xl sm:text-2xl font-extrabold text-white tracking-tight">
            Employee Experience: Testing the Adaptive AI Attacker
          </h2>
          <p className="text-xs text-slate-300 mt-1 max-w-2xl leading-relaxed">
            Experience being the target employee (<strong className="text-white">{currentEmployee.name}</strong> — {currentEmployee.role}). Choose to ignore, click, or report. Notice how the AI attacker dynamically pivots its persona and urgency if you ignore it!
          </p>
        </div>

        <div className="flex items-center gap-2.5 relative z-10">
          <button
            onClick={onOpenVoiceCall}
            className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-gradient-to-r from-amber-500 to-rose-600 hover:from-amber-400 hover:to-rose-500 text-white font-semibold text-xs shadow-lg shadow-amber-500/25 transition-all duration-150 hover:scale-[1.02] border border-amber-300/30"
          >
            <PhoneCall className="w-4 h-4" />
            <span>Simulate Vishing Call</span>
          </button>

          <button
            onClick={handleReset}
            className="flex items-center gap-1.5 px-3.5 py-2.5 rounded-xl bg-slate-900/90 hover:bg-slate-800 text-slate-200 text-xs font-medium border border-slate-700/80 transition-colors"
          >
            <RotateCcw className="w-3.5 h-3.5 text-cyan-400" />
            <span>Reset Demo</span>
          </button>
        </div>
      </div>

      {/* Main Grid: Outlook Inbox Client vs. AI Attacker Neural Reasoning Console */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        
        {/* Left Column: Simulated Employee Webmail Inbox */}
        <div className="lg:col-span-8 bg-slate-900/95 border border-slate-800 rounded-3xl overflow-hidden shadow-2xl flex flex-col backdrop-blur-xl">
          
          {/* Email Client Window Chrome */}
          <div className="bg-[#090e1a] px-4 py-3 border-b border-slate-800/80 flex items-center justify-between text-xs">
            <div className="flex items-center gap-3">
              <div className="flex gap-1.5">
                <span className="w-3 h-3 rounded-full bg-rose-500/80 inline-block border border-rose-400/40" />
                <span className="w-3 h-3 rounded-full bg-amber-500/80 inline-block border border-amber-400/40" />
                <span className="w-3 h-3 rounded-full bg-emerald-500/80 inline-block border border-emerald-400/40" />
              </div>
              <div className="flex items-center gap-2 pl-2 border-l border-slate-800">
                <Inbox className="w-4 h-4 text-cyan-400" />
                <span className="font-bold text-white tracking-wide">Outlook Webmail Client</span>
                <span className="text-slate-400 text-[11px] font-mono">({currentEmployee.email})</span>
              </div>
            </div>

            {/* Quick PhishAlert Button */}
            <button
              onClick={handleReport}
              disabled={isReported || isCompromised}
              className={`cyber-shimmer flex items-center gap-1.5 px-3.5 py-1.5 rounded-xl text-xs font-bold transition-all shadow-md ${
                isReported
                  ? 'bg-emerald-600 text-white cursor-default border border-emerald-400/40'
                  : 'bg-gradient-to-r from-emerald-600 to-teal-600 hover:from-emerald-500 hover:to-teal-500 text-white shadow-emerald-600/30 border border-emerald-400/30 hover:scale-[1.02]'
              }`}
            >
              <ShieldCheck className="w-4 h-4 text-emerald-200" />
              <span>{isReported ? '✓ Reported to SOC!' : '🛡️ PhishAlert (Report to SOC)'}</span>
            </button>
          </div>

          {/* Email Content Header */}
          <div className="p-6 border-b border-slate-800/80 space-y-2.5 text-xs bg-slate-950/40">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2.5">
                <div className="w-9 h-9 rounded-full bg-gradient-to-br from-indigo-600 to-slate-800 flex items-center justify-center font-bold text-white text-xs border border-indigo-400/40 shadow-sm">
                  {currentStep.persona.charAt(0)}
                </div>
                <div>
                  <div className="font-bold text-white text-sm tracking-tight">{currentStep.persona}</div>
                  <div className="text-[11px] font-mono text-rose-400/90 flex items-center gap-1.5">
                    <span>&lt;dispatch-gateway-secure.com&gt;</span>
                    <span className="px-1 py-0.2 rounded bg-rose-950 text-rose-400 border border-rose-800 text-[9px] font-bold">UNVERIFIED EXTERNAL</span>
                  </div>
                </div>
              </div>

              <span className={`px-2.5 py-1 rounded-full text-[10px] font-bold border uppercase tracking-wider ${
                currentStep.urgency === 'Extreme' ? 'bg-rose-950/80 text-rose-300 border-rose-800 shadow-[0_0_10px_rgba(244,63,94,0.3)]' :
                currentStep.urgency === 'High' ? 'bg-amber-950/80 text-amber-300 border-amber-800 shadow-[0_0_10px_rgba(245,158,11,0.3)]' :
                'bg-slate-800 text-slate-300 border-slate-700'
              }`}>
                {currentStep.urgency} Urgency
              </span>
            </div>

            <h3 className="text-base sm:text-lg font-bold text-white pt-1">{currentStep.emailSubject}</h3>
            <div className="text-[11px] text-slate-400 font-mono">
              To: <strong className="text-slate-300">{currentEmployee.name}</strong> &lt;{currentEmployee.email}&gt; • Department: {currentEmployee.department}
            </div>
          </div>

          {/* Email Body */}
          <div className="p-6 text-xs text-slate-200 leading-relaxed space-y-4 flex-1 bg-slate-900/50">
            <p>Dear {currentEmployee.name},</p>
            <p className="text-sm font-sans">{currentStep.emailPreview}</p>
            
            {/* Phishing Anchor / Button */}
            <div className="py-2">
              <button
                onClick={handleClickLink}
                className="px-4 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-500 text-white font-semibold text-xs shadow-md shadow-blue-600/30 transition-all flex items-center gap-2"
              >
                <span>Authorize & Verify Credentials Now</span>
                <ExternalLink className="w-3.5 h-3.5" />
              </button>
            </div>

            <p className="text-[11px] text-slate-400 font-mono pt-4 border-t border-slate-800/80">
              NovaTech Security & Automated Governance Dispatcher • Internal Memo NX-{currentStep.stepNumber}88
            </p>
          </div>

          {/* Interactive Response Bar: Test Employee Action */}
          <div className="p-4 bg-slate-950 border-t border-slate-800 flex flex-col sm:flex-row items-center justify-between gap-3">
            <span className="text-xs text-slate-400">
              <strong>Simulate Reaction:</strong> What would you do with this email?
            </span>

            <div className="flex items-center gap-2 w-full sm:w-auto">
              <button
                onClick={handleIgnore}
                disabled={isReported || isCompromised}
                className="flex-1 sm:flex-initial flex items-center justify-center gap-1.5 px-3.5 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold border border-slate-700 transition-colors"
                title="Ignore the message. The AI attacker will adapt and escalate in Step 2!"
              >
                <Trash2 className="w-3.5 h-3.5 text-slate-400" />
                <span>Ignore / Delete (Trigger AI Adaptation)</span>
              </button>

              <button
                onClick={handleClickLink}
                disabled={isReported || isCompromised}
                className="flex-1 sm:flex-initial flex items-center justify-center gap-1.5 px-3.5 py-2 rounded-xl bg-rose-600 hover:bg-rose-500 text-white text-xs font-semibold shadow-md shadow-rose-600/20 transition-all"
              >
                <AlertTriangle className="w-3.5 h-3.5" />
                <span>Click Link & Enter Creds</span>
              </button>
            </div>
          </div>
        </div>

        {/* Right Column: AI Attacker Neural Reasoning Console */}
        <div className="lg:col-span-4 bg-slate-900/90 border border-slate-800 rounded-2xl p-5 space-y-4 shadow-xl">
          <div className="flex items-center justify-between pb-3 border-b border-slate-800">
            <div className="flex items-center gap-2">
              <Zap className="w-4 h-4 text-cyan-400" />
              <h4 className="text-xs font-bold uppercase tracking-wider text-white">
                AI Attacker Adaptive Logic
              </h4>
            </div>
            <span className="text-[10px] text-cyan-400 font-mono bg-cyan-950/80 px-2 py-0.5 rounded border border-cyan-800/80">
              Stage {currentStep.stepNumber} of 4
            </span>
          </div>

          <div className="p-3 bg-slate-950/80 border border-slate-800 rounded-xl space-y-1.5 text-xs">
            <span className="text-slate-400 text-[10px] font-bold uppercase tracking-wider block">
              Active Strategy Engine
            </span>
            <div className="font-bold text-white text-sm">
              🎯 Tactic: {currentStep.tactic}
            </div>
            <p className="text-slate-300 text-[11px] leading-relaxed">
              <strong>Why this approach:</strong> {currentStep.aiReasoning}
            </p>
          </div>

          {/* Live Adaptive Decision Log */}
          <div>
            <span className="text-xs font-bold uppercase tracking-wider text-slate-400 block mb-2">
              Cognitive Adaptation Event Stream
            </span>

            <div className="space-y-2 max-h-64 overflow-y-auto pr-1">
              {aiThinkingLog.length > 0 ? (
                aiThinkingLog.map((log, idx) => (
                  <div key={idx} className="p-2.5 rounded-lg bg-slate-950/90 border border-cyan-800/40 text-[11px] font-mono text-cyan-300 leading-relaxed animate-fade-in">
                    {log}
                  </div>
                ))
              ) : (
                <div className="p-4 rounded-xl bg-slate-950/40 border border-slate-800 text-[11px] text-slate-500 text-center">
                  Waiting for employee reaction. Click <strong>"Ignore / Delete"</strong> to watch the AI attacker adapt its tactic in real-time!
                </div>
              )}
            </div>
          </div>

          {/* Outcome Status Card */}
          {isReported && (
            <div className="p-3.5 rounded-xl bg-emerald-950/80 border border-emerald-800 text-xs space-y-1 animate-fade-in">
              <div className="flex items-center gap-2 font-bold text-emerald-300">
                <CheckCircle2 className="w-4 h-4" /> Attack Defeated & Reported!
              </div>
              <p className="text-slate-300 text-[11px]">
                Target employee followed company security policy. Security score increased by +15 points!
              </p>
            </div>
          )}

          {isCompromised && (
            <div className="p-3.5 rounded-xl bg-rose-950/80 border border-rose-800 text-xs space-y-1 animate-fade-in">
              <div className="flex items-center gap-2 font-bold text-rose-300">
                <AlertTriangle className="w-4 h-4" /> Security Breach Compromised!
              </div>
              <p className="text-slate-300 text-[11px]">
                Target employee surrendered credentials. Automated Just-in-Time micro-training triggered.
              </p>
            </div>
          )}
        </div>
      </div>

      {/* Modal: Fake Credential Harvest Login Dialog */}
      {showFakeLoginPage && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-sm">
          <div className="relative w-full max-w-md bg-white text-slate-900 rounded-2xl p-6 shadow-2xl">
            <div className="flex items-center gap-3 pb-4 border-b border-slate-200">
              <div className="w-8 h-8 rounded bg-blue-600 text-white font-bold flex items-center justify-center text-sm">
                M
              </div>
              <div>
                <h3 className="font-bold text-sm text-slate-900">Microsoft Entra Single Sign-On</h3>
                <p className="text-xs text-slate-500">Corporate Identity Verification Gateway</p>
              </div>
            </div>

            <form onSubmit={handleFakeLoginSubmit} className="mt-4 space-y-4 text-xs">
              <div className="p-2.5 rounded bg-amber-50 border border-amber-200 text-amber-800 text-[11px]">
                ⚠️ <strong>Simulated Malicious Webpage:</strong> This mimics the adversary's phishing landing page designed to capture credentials.
              </div>

              <div>
                <label className="block text-slate-700 font-semibold mb-1">Account Email</label>
                <input
                  type="email"
                  value={currentEmployee.email}
                  readOnly
                  className="w-full bg-slate-100 border border-slate-300 rounded-lg px-3 py-2 text-slate-700"
                />
              </div>

              <div>
                <label className="block text-slate-700 font-semibold mb-1">Corporate Password</label>
                <input
                  type="password"
                  placeholder="Enter your Active Directory password"
                  value={fakePassword}
                  onChange={(e) => setFakePassword(e.target.value)}
                  required
                  className="w-full bg-white border border-slate-300 rounded-lg px-3 py-2 text-slate-900 focus:outline-none focus:border-blue-500"
                />
              </div>

              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setShowFakeLoginPage(false)}
                  className="px-3 py-2 bg-slate-100 hover:bg-slate-200 text-slate-700 rounded-lg font-semibold"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-lg font-semibold shadow-md"
                >
                  Sign In (Submit to Attacker)
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Modal: Just-In-Time Educational Cognitive Debrief Screen */}
      {showDebriefModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/85 backdrop-blur-md">
          <div className="relative w-full max-w-xl bg-[#0c1220] border-2 border-rose-500/50 rounded-2xl p-6 shadow-2xl space-y-4">
            <div className="flex items-center gap-3 pb-3 border-b border-slate-800">
              <div className="w-10 h-10 rounded-xl bg-rose-950 flex items-center justify-center border border-rose-800 text-rose-400">
                <ShieldAlert className="w-6 h-6" />
              </div>
              <div>
                <h3 className="text-lg font-extrabold text-white">Oops! This Was a Phishing Simulation</h3>
                <p className="text-xs text-rose-400 font-semibold">
                  You entered your credentials on an unverified link. Don't worry — your actual data is safe!
                </p>
              </div>
            </div>

            <div className="space-y-3 text-xs text-slate-300">
              <p>
                In a real attack, your corporate password and session tokens would have been compromised. Here are the <strong>key red flags</strong> you missed in this message:
              </p>

              <div className="space-y-2 bg-slate-950/80 p-3 rounded-xl border border-slate-800 text-xs">
                <div className="flex items-start gap-2">
                  <span className="text-rose-400 font-bold">1. Urgency Pressure:</span>
                  <span>The sender pressured you with a tight cutoff to prevent you from thinking critically.</span>
                </div>
                <div className="flex items-start gap-2">
                  <span className="text-rose-400 font-bold">2. Authority Deference:</span>
                  <span>The sender claimed to be an executive or IT authority to intimidate questioning.</span>
                </div>
                <div className="flex items-start gap-2">
                  <span className="text-rose-400 font-bold">3. Spoofed Link Domain:</span>
                  <span>The login destination did not match your legitimate company single-sign-on domain.</span>
                </div>
              </div>

              <div className="p-3 bg-cyan-950/40 border border-cyan-800/50 rounded-xl flex items-center justify-between">
                <div>
                  <span className="font-bold text-cyan-300 block">Personalized Micro-Module Assigned</span>
                  <span className="text-[11px] text-slate-400">Urgency Hijacking & Cognitive Slow-Down (6 mins)</span>
                </div>
                <button
                  onClick={() => setShowDebriefModal(false)}
                  className="px-3 py-1.5 bg-cyan-600 hover:bg-cyan-500 text-white rounded-lg font-semibold text-xs shadow-md"
                >
                  Start Training
                </button>
              </div>
            </div>

            <div className="flex justify-end pt-2">
              <button
                onClick={() => setShowDebriefModal(false)}
                className="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-lg text-xs font-semibold"
              >
                Close & Return to Inbox
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
