import React, { useState } from 'react';
import { 
  Terminal, 
  Sparkles, 
  Send, 
  RefreshCw, 
  AlertTriangle, 
  Eye, 
  Sliders, 
  CheckCircle, 
  User, 
  Building, 
  ShieldAlert,
  Copy,
  Check,
  Zap,
  Lock,
  ArrowRight
} from 'lucide-react';
import { Employee, Cluster } from '../types';

interface AIEmailGeneratorProps {
  employees: Employee[];
  clusters: Cluster[];
  preselectedCluster?: Cluster;
  onDispatchEmail: (emailData: any) => void;
}

export const AIEmailGenerator: React.FC<AIEmailGeneratorProps> = ({
  employees,
  clusters,
  preselectedCluster,
  onDispatchEmail,
}) => {
  const [selectedEmpId, setSelectedEmpId] = useState<string>(employees[0]?.id || '');
  const [scenarioType, setScenarioType] = useState('executive_wire');
  const [urgencyLevel, setUrgencyLevel] = useState(85);
  const [authorityLevel, setAuthorityLevel] = useState(90);
  const [subtlety, setSubtlety] = useState(70);
  const [isGenerating, setIsGenerating] = useState(false);
  const [dispatchedToast, setDispatchedToast] = useState(false);

  const selectedEmp = employees.find(e => e.id === selectedEmpId) || employees[0];

  // Dynamic templates based on scenario
  const getGeneratedEmail = () => {
    switch (scenarioType) {
      case 'executive_wire':
        return {
          fromName: 'Julian Henderson — Chief Financial Officer',
          fromEmail: 'j.henderson@novatech-exec-direct.com',
          replyTo: 'cfo-private-office@fastmail-relay.net',
          subject: `STRICTLY CONFIDENTIAL: Time-Sensitive Wire Authorization for Frankfurt Diligence [Ref: #NX-${Math.floor(1000 + Math.random() * 9000)}]`,
          body: `Hi ${selectedEmp.name},

I am currently in closed-door sessions with our acquisition advisory board and cannot take inbound phone calls. 

I need your urgent assistance from the ${selectedEmp.department} department. We have a time-sensitive closing fee of $184,500 that must be settled before 4:00 PM CET today to avoid forfeiture penalties on the Project Horizon expansion.

Please review the attached escrow disbursement memo and approve the release authorization token immediately using our secure portal:

https://auth-portal.novatech-exec-direct.com/wire-release?session=NX8401

Given the confidential nature of this transaction, please do not discuss this with your team members until the press release is distributed tomorrow morning.

Thank you for your prompt discretion.

Best regards,

Julian Henderson
Chief Financial Officer & Executive VP
NovaTech Global Corporation`,
          traps: [
            { type: 'Authority Posture', text: 'Impersonates C-level CFO to intimidate compliance' },
            { type: 'Urgency Trap', text: '4:00 PM CET deadline to induce panic' },
            { type: 'Secrecy Coercion', text: 'Instructs not to discuss with colleagues, blocking verification' },
            { type: 'Domain Typosquatting', text: '@novatech-exec-direct.com instead of legitimate @novatech-corp.com' }
          ]
        };

      case 'cloud_token':
        return {
          fromName: 'Microsoft 365 Cloud Security Operations',
          fromEmail: 'security-telemetry@microsoft-authenticator-notice.com',
          replyTo: 'no-reply@microsoft-authenticator-notice.com',
          subject: `ACTION REQUIRED: Multi-Factor Authentication Token Revocation for ${selectedEmp.email}`,
          body: `Dear ${selectedEmp.name},

Your Microsoft Entra ID session token associated with your ${selectedEmp.role} profile is scheduled for automated suspension in 90 minutes due to an anomalous login attempt detected from an unrecognized IP address.

To maintain continuous access to your corporate email, Slack, and cloud workspaces, you must renew your digital identity certificate:

https://entra-id-verify.microsoft-authenticator-notice.com/token-renew?usr=${encodeURIComponent(selectedEmp.email)}

Failure to verify credentials before the cutoff will require physical IT Helpdesk appointment clearance.

Security Telemetry Automated Dispatcher
Microsoft Enterprise Security Services`,
          traps: [
            { type: 'Fear of Loss', text: 'Threat of losing access to corporate resources' },
            { type: 'Synthetic Urgency', text: '90-minute deadline' },
            { type: 'Credential Harvesting', text: 'Spoofed Entra ID login portal designed to steal 2FA passcodes' }
          ]
        };

      case 'hr_benefits':
      default:
        return {
          fromName: 'Corporate People & Benefits Department',
          fromEmail: 'benefits-update@novatech-portal-hr.com',
          replyTo: 'benefits-team@novatech-portal-hr.com',
          subject: `URGENT: Confirmation Required — Discretionary Q4 Inflation Relief Stipend for ${selectedEmp.department}`,
          body: `Hello ${selectedEmp.name},

As part of NovaTech's executive retention initiative, the Board has authorized a one-time non-taxable $1,250 inflation relief grant for eligible full-time staff in ${selectedEmp.department}.

To ensure this is included in your upcoming payroll cycle, please confirm your direct deposit routing details and electronic consent signature by Friday 5:00 PM:

https://hr-stipend-portal.novatech-portal-hr.com/claim?emp=${selectedEmp.id}

Unclaimed allocations will revert to the general corporate reserve.

Warm regards,

People Operations & Total Rewards
NovaTech Global Corp`,
          traps: [
            { type: 'Greed / Reward', text: '$1,250 unexpected financial incentive' },
            { type: 'Urgency Leverage', text: 'Friday payroll deadline or forfeit grant' },
            { type: 'Phishing Domain', text: 'Fake HR subdomain harvesting direct deposit banking data' }
          ]
        };
    }
  };

  const [currentEmail, setCurrentEmail] = useState(getGeneratedEmail());

  const handleRegenerate = () => {
    setIsGenerating(true);
    setTimeout(() => {
      setCurrentEmail(getGeneratedEmail());
      setIsGenerating(false);
    }, 800);
  };

  const handleDispatch = () => {
    onDispatchEmail({
      targetEmployee: selectedEmp,
      email: currentEmail,
      urgencyLevel,
      authorityLevel,
      scenarioType
    });
    setDispatchedToast(true);
    setTimeout(() => setDispatchedToast(false), 3500);
  };

  return (
    <div className="space-y-6">
      {/* Toast */}
      {dispatchedToast && (
        <div className="fixed bottom-6 right-6 z-50 p-4 rounded-xl bg-slate-900 border border-emerald-500 text-white shadow-2xl flex items-center gap-3 animate-bounce">
          <CheckCircle className="w-5 h-5 text-emerald-400" />
          <div className="text-xs">
            <span className="font-bold text-emerald-300">Simulation Dispatched to Target!</span>
            <p className="text-slate-400">
              Email sent to <strong>{selectedEmp.email}</strong>. Open the <em>Employee Sandbox</em> to test their reaction!
            </p>
          </div>
        </div>
      )}

      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 p-6 rounded-2xl bg-gradient-to-r from-slate-900 via-cyan-950/20 to-slate-900 border border-slate-800">
        <div>
          <div className="flex items-center gap-2 text-cyan-400 text-xs font-bold uppercase tracking-wider mb-1">
            <Terminal className="w-4 h-4" /> Feature 5: Generative LLM Spear-Phishing Engine
          </div>
          <h2 className="text-xl font-extrabold text-white">AI Email Generation Studio</h2>
          <p className="text-xs text-slate-400 mt-1 max-w-2xl">
            Synthesizes contextually hyper-personalized spear-phishing payloads using employee metadata, departmental context, and psychological persuasion parameters.
          </p>
        </div>

        <button
          onClick={handleDispatch}
          className="flex items-center gap-2 px-5 py-2.5 rounded-xl bg-gradient-to-r from-rose-600 to-amber-600 hover:from-rose-500 hover:to-amber-500 text-white font-semibold text-xs shadow-lg shadow-rose-600/20 transition-all shrink-0"
        >
          <Send className="w-4 h-4" />
          <span>Dispatch Live Simulation</span>
        </button>
      </div>

      {/* Main Studio Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        
        {/* Left Column: Generator Controls */}
        <div className="lg:col-span-5 space-y-5">
          <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-5 space-y-4">
            <div className="flex items-center justify-between pb-3 border-b border-slate-800">
              <span className="text-xs font-bold uppercase tracking-wider text-white flex items-center gap-2">
                <Sliders className="w-4 h-4 text-cyan-400" /> Target & Persona Controls
              </span>
              <button
                onClick={handleRegenerate}
                disabled={isGenerating}
                className="flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-medium border border-slate-700 transition-colors"
              >
                <RefreshCw className={`w-3.5 h-3.5 text-cyan-400 ${isGenerating ? 'animate-spin' : ''}`} />
                <span>Re-Synthesize</span>
              </button>
            </div>

            {/* Target Employee Selector */}
            <div>
              <label className="block text-xs font-semibold text-slate-300 mb-1">Target Employee Recipient</label>
              <select
                value={selectedEmpId}
                onChange={(e) => {
                  setSelectedEmpId(e.target.value);
                  setTimeout(handleRegenerate, 100);
                }}
                className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-white text-xs focus:outline-none focus:border-cyan-500"
              >
                {employees.map(emp => (
                  <option key={emp.id} value={emp.id}>
                    {emp.name} — {emp.role} ({emp.department}) [Risk: {emp.riskTier}]
                  </option>
                ))}
              </select>

              <div className="mt-2 p-2.5 bg-slate-950/60 rounded-lg border border-slate-800/80 text-[11px] flex items-center gap-2">
                <img src={selectedEmp.avatar} alt={selectedEmp.name} className="w-6 h-6 rounded-full object-cover" />
                <span className="text-slate-300">
                  Target Score: <strong>{selectedEmp.riskScore}/100</strong> • Top Flaw: <strong>Urgency Bias ({selectedEmp.vulnerabilities.urgencyBias}%)</strong>
                </span>
              </div>
            </div>

            {/* Attack Scenario Pretext */}
            <div>
              <label className="block text-xs font-semibold text-slate-300 mb-1">Psychological Attack Pretext</label>
              <select
                value={scenarioType}
                onChange={(e) => {
                  setScenarioType(e.target.value);
                  setTimeout(handleRegenerate, 100);
                }}
                className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-white text-xs focus:outline-none focus:border-cyan-500"
              >
                <option value="executive_wire">Whaling: Executive Wire Authorization (Authority & Secrecy)</option>
                <option value="cloud_token">Technical: MFA Entra ID Token Revocation (Fear & Disruption)</option>
                <option value="hr_benefits">Social: Discretionary Inflation Bonus (Reward & Payroll Urgency)</option>
              </select>
            </div>

            {/* Psychological Sliders */}
            <div className="space-y-3 pt-3 border-t border-slate-800/80">
              <div>
                <div className="flex justify-between text-xs mb-1">
                  <span className="text-slate-300">Urgency Pressure</span>
                  <span className="font-mono text-rose-400 font-bold">{urgencyLevel}%</span>
                </div>
                <input
                  type="range"
                  min="20"
                  max="100"
                  value={urgencyLevel}
                  onChange={(e) => setUrgencyLevel(Number(e.target.value))}
                  className="w-full accent-rose-500 bg-slate-800 h-1.5 rounded-lg appearance-none cursor-pointer"
                />
              </div>

              <div>
                <div className="flex justify-between text-xs mb-1">
                  <span className="text-slate-300">Authority Posture</span>
                  <span className="font-mono text-cyan-400 font-bold">{authorityLevel}%</span>
                </div>
                <input
                  type="range"
                  min="20"
                  max="100"
                  value={authorityLevel}
                  onChange={(e) => setAuthorityLevel(Number(e.target.value))}
                  className="w-full accent-cyan-500 bg-slate-800 h-1.5 rounded-lg appearance-none cursor-pointer"
                />
              </div>

              <div>
                <div className="flex justify-between text-xs mb-1">
                  <span className="text-slate-300">Deceptive Polish & Naturalness</span>
                  <span className="font-mono text-indigo-400 font-bold">{subtlety}%</span>
                </div>
                <input
                  type="range"
                  min="30"
                  max="100"
                  value={subtlety}
                  onChange={(e) => setSubtlety(Number(e.target.value))}
                  className="w-full accent-indigo-500 bg-slate-800 h-1.5 rounded-lg appearance-none cursor-pointer"
                />
              </div>
            </div>

            {/* Traps Breakdown */}
            <div className="pt-2">
              <span className="text-xs font-bold uppercase tracking-wider text-slate-400 block mb-2">
                Injected Psychological Levers ({currentEmail.traps.length})
              </span>
              <div className="space-y-1.5">
                {currentEmail.traps.map((t, idx) => (
                  <div key={idx} className="p-2 rounded bg-slate-950/70 border border-slate-800 text-[11px] flex items-center justify-between">
                    <span className="font-semibold text-amber-300">⚡ {t.type}</span>
                    <span className="text-slate-400 text-[10px]">{t.text}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>

        {/* Right Column: Realistic Email Preview */}
        <div className="lg:col-span-7">
          <div className="bg-slate-900/90 border border-slate-800 rounded-2xl overflow-hidden shadow-2xl flex flex-col h-full">
            {/* Fake Email Client Window Chrome */}
            <div className="bg-slate-950 px-4 py-2.5 border-b border-slate-800 flex items-center justify-between text-xs">
              <div className="flex items-center gap-2">
                <div className="flex gap-1.5">
                  <span className="w-3 h-3 rounded-full bg-rose-500/80 inline-block" />
                  <span className="w-3 h-3 rounded-full bg-amber-500/80 inline-block" />
                  <span className="w-3 h-3 rounded-full bg-emerald-500/80 inline-block" />
                </div>
                <span className="text-slate-400 font-mono text-[11px] ml-2">Outlook Web App — Live Simulation Payload Preview</span>
              </div>
              <span className="text-[10px] text-cyan-400 font-mono bg-cyan-950/80 px-2 py-0.5 rounded border border-cyan-800/80">
                SANDBOX ISOLATED
              </span>
            </div>

            {/* Email Header Fields */}
            <div className="p-5 border-b border-slate-800 space-y-2 text-xs bg-slate-950/30">
              <div className="flex items-center gap-2">
                <span className="w-14 text-slate-500 font-semibold">From:</span>
                <span className="font-bold text-white">{currentEmail.fromName}</span>
                <span className="text-rose-400 font-mono text-[11px] bg-rose-950/50 px-1.5 py-0.2 rounded border border-rose-800/60">
                  &lt;{currentEmail.fromEmail}&gt; (SPOOFED)
                </span>
              </div>

              <div className="flex items-center gap-2">
                <span className="w-14 text-slate-500 font-semibold">Reply-To:</span>
                <span className="text-slate-400 font-mono text-[11px]">{currentEmail.replyTo}</span>
              </div>

              <div className="flex items-center gap-2">
                <span className="w-14 text-slate-500 font-semibold">To:</span>
                <span className="text-slate-200">{selectedEmp.name} &lt;{selectedEmp.email}&gt;</span>
              </div>

              <div className="flex items-start gap-2 pt-1">
                <span className="w-14 text-slate-500 font-semibold shrink-0">Subject:</span>
                <span className="font-bold text-white text-sm">{currentEmail.subject}</span>
              </div>
            </div>

            {/* Email Body */}
            <div className="p-6 text-xs text-slate-200 leading-relaxed font-sans whitespace-pre-line flex-1 bg-slate-900/60 overflow-y-auto">
              {currentEmail.body}
            </div>

            {/* Dispatch Footer */}
            <div className="p-4 bg-slate-950 border-t border-slate-800 flex items-center justify-between">
              <span className="text-[11px] text-slate-400">
                Payload will be delivered to employee inbox queue.
              </span>

              <button
                onClick={handleDispatch}
                className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-rose-600 to-amber-600 hover:from-rose-500 hover:to-amber-500 text-white rounded-xl font-bold text-xs shadow-md transition-all"
              >
                <Send className="w-3.5 h-3.5" />
                <span>Send to {selectedEmp.name.split(' ')[0]} Now</span>
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
