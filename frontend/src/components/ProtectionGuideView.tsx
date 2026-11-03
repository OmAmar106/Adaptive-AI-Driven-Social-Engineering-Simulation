import React from 'react';
import { 
  ShieldCheck, 
  ArrowLeft, 
  Lock, 
  PhoneCall, 
  Mail, 
  Clock,
  ExternalLink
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
    <div className="max-w-4xl mx-auto space-y-6 py-2">
      
      {/* Header */}
      <div className="flex items-center justify-between pb-3 border-b border-[#ded9cc] dark:border-white/[0.08]">
        <div className="flex items-center gap-3">
          <button
            onClick={onBack}
            className="p-1.5 rounded-sm bg-[#ffffff] dark:bg-[#1a1c22] hover:bg-[#edebe4] dark:hover:bg-[#23262f] border border-[#ded9cc] dark:border-white/[0.1] text-[#4b4e57] dark:text-[#a5abb8] active:scale-[0.98] transition-all duration-200 ease-out cursor-pointer"
            title="Back"
          >
            <ArrowLeft className="w-4 h-4" />
          </button>
          <div>
            <div className="font-mono text-[10px] tracking-wider uppercase text-[#737067] dark:text-[#888d9c]">
              Defensive Directives // Policy v3.1
            </div>
            <h2 className="text-xl font-bold tracking-tight text-[#18191c] dark:text-[#edebe6]">
              Protection against Cyber Attacks
            </h2>
          </div>
        </div>

        <button
          onClick={onRequestTest}
          className="px-3.5 py-1.5 rounded-sm bg-petrol-700 dark:bg-petrol-600 hover:bg-petrol-800 dark:hover:bg-petrol-500 text-white font-bold text-xs shadow-micro border border-petrol-800 dark:border-petrol-400 active:scale-[0.98] transition-all cursor-pointer"
        >
          <span>Commission Assessment</span>
        </button>
      </div>

      {/* Guide Cards: Asymmetric 2x2 Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        
        {/* Rule 1: The 30-Second Breath Rule */}
        <div className="cyber-card p-5 sm:p-6 rounded-md space-y-2 border">
          <div className="flex items-center justify-between">
            <span className="font-mono text-[10px] uppercase text-[#737067] dark:text-[#888d9c]">Protocol 01</span>
            <Clock className="w-4 h-4 text-amberwarm-600 dark:text-amberwarm-400" />
          </div>
          <h3 className="text-sm font-bold text-[#18191c] dark:text-[#edebe6]">
            The 30-Second Cognitive Pause
          </h3>
          <p className="text-xs text-[#5f636f] dark:text-[#9ea3b1] leading-relaxed">
            Attack pretexts rely on artificial urgency (e.g. &ldquo;Escrow account closes in 45 minutes&rdquo;) to bypass executive judgment. When an email or message demands an immediate wire, stop for 30 seconds to inspect message headers.
          </p>
        </div>

        {/* Rule 2: Out-of-Band Financial Verification */}
        <div className="cyber-card p-5 sm:p-6 rounded-md space-y-2 border">
          <div className="flex items-center justify-between">
            <span className="font-mono text-[10px] uppercase text-[#737067] dark:text-[#888d9c]">Protocol 02</span>
            <Lock className="w-4 h-4 text-petrol-700 dark:text-petrol-400" />
          </div>
          <h3 className="text-sm font-bold text-[#18191c] dark:text-[#edebe6]">
            Dual-Channel Escrow Verification
          </h3>
          <p className="text-xs text-[#5f636f] dark:text-[#9ea3b1] leading-relaxed">
            Never authorize payment releases, vendor wire changes, or gift card disbursements based on an email alone. Always initiate verbal confirmation over a pre-verified corporate telephone extension.
          </p>
        </div>

        {/* Rule 3: Handling High-Pressure Callers (Vishing) */}
        <div className="cyber-card p-5 sm:p-6 rounded-md space-y-2 border">
          <div className="flex items-center justify-between">
            <span className="font-mono text-[10px] uppercase text-[#737067] dark:text-[#888d9c]">Protocol 03</span>
            <PhoneCall className="w-4 h-4 text-crimson-600 dark:text-crimson-400" />
          </div>
          <h3 className="text-sm font-bold text-[#18191c] dark:text-[#edebe6]">
            Inbound Voice Vishing Defense
          </h3>
          <p className="text-xs text-[#5f636f] dark:text-[#9ea3b1] leading-relaxed">
            Legitimate IT engineers will never ask you to disclose 6-digit MFA one-time passcodes over an inbound call. Challenge the caller for an open ServiceNow incident ID and terminate the call immediately if pressure escalates.
          </p>
        </div>

        {/* Rule 4: Domain Typosquatting Inspection */}
        <div className="cyber-card p-5 sm:p-6 rounded-md space-y-2 border">
          <div className="flex items-center justify-between">
            <span className="font-mono text-[10px] uppercase text-[#737067] dark:text-[#888d9c]">Protocol 04</span>
            <Mail className="w-4 h-4 text-petrol-700 dark:text-petrol-400" />
          </div>
          <h3 className="text-sm font-bold text-[#18191c] dark:text-[#edebe6]">
            Domain Typosquatting Inspection
          </h3>
          <p className="text-xs text-[#5f636f] dark:text-[#9ea3b1] leading-relaxed">
            Examine the exact domain string following the &lsquo;@&rsquo; sign. Adversaries register lookalikes such as <code className="bg-[#edebe4] dark:bg-[#121317] px-1 py-0.5 rounded-sm font-mono text-[11px]">novatech-portal-security.com</code> to simulate authentic portals.
          </p>
        </div>
      </div>

      {/* Incident Reporting Directive: High-Fidelity Callout */}
      <div className="p-5 rounded-md border border-[#ded9cc] dark:border-white/[0.12] bg-[#edebe4]/50 dark:bg-[#15161b] space-y-2">
        <div className="flex items-center gap-2 font-bold text-xs uppercase font-mono tracking-wider text-[#18191c] dark:text-[#edebe6]">
          <ShieldCheck className="w-4 h-4 text-petrol-700 dark:text-petrol-400" />
          <span>Mandatory SOC Escalation: The 1-Click PhishAlert Button</span>
        </div>
        <p className="text-xs text-[#5f636f] dark:text-[#9ea3b1] leading-relaxed">
          If you receive an unverified prompt, do not click embedded hyperlinks or reply to the sender. Click the <strong>PhishAlert</strong> button located in your Outlook or Gmail client ribbon to immediately quarantine the message and dispatch metadata to the SOC incident queue.
        </p>
      </div>
    </div>
  );
};
