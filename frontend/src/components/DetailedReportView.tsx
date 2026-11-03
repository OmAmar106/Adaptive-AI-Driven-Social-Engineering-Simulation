import React, { useState } from 'react';
import { 
  ArrowLeft, 
  Printer, 
  Play, 
  Pause, 
  Download, 
  Mail, 
  PhoneCall, 
  MessageSquare,
  FileCheck,
  CheckCircle2,
  AlertOctagon,
  Clock
} from 'lucide-react';
import { WireframePastRequest, WireframeCallRecording, WireframeMailSent } from '../types';

interface DetailedReportViewProps {
  request: WireframePastRequest;
  onBack: () => void;
  onOpenChatbot: (req: WireframePastRequest) => void;
}

export const DetailedReportView: React.FC<DetailedReportViewProps> = ({
  request,
  onBack,
  onOpenChatbot,
}) => {
  const [playingAudioId, setPlayingAudioId] = useState<string | null>(null);

  // Audio speech synthesis simulation
  const handlePlayAudio = (rec: WireframeCallRecording) => {
    if (playingAudioId === rec.id) {
      if ('speechSynthesis' in window) {
        window.speechSynthesis.cancel();
      }
      setPlayingAudioId(null);
      return;
    }

    setPlayingAudioId(rec.id);
    if ('speechSynthesis' in window) {
      window.speechSynthesis.cancel();
      const utterance = new SpeechSynthesisUtterance(rec.scriptText);
      utterance.rate = 1.0;
      utterance.onend = () => setPlayingAudioId(null);
      utterance.onerror = () => setPlayingAudioId(null);
      window.speechSynthesis.speak(utterance);
    } else {
      setTimeout(() => setPlayingAudioId(null), 3000);
    }
  };

  const handleDownloadTranscript = (rec: WireframeCallRecording) => {
    const text = `VISHING CALL TRANSCRIPT // SOC-AUDIT-2026\nAssessment Date: ${request.date}\nTarget Name: ${rec.name}\nPhone Line: ${rec.phone}\nCall Duration: ${rec.duration}\nScenario: ${rec.scenario}\nDefensive Outcome: ${rec.status}\n\nAudio Script / Dialogue Content:\n${rec.scriptText}\n\nVerified by AegisPhish AI Automated Telemetry Engine.`;
    const blob = new Blob([text], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `vishing-transcript-${rec.name.toLowerCase().replace(/\s+/g, '-')}.txt`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const handlePrint = () => {
    window.print();
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6 py-2">
      
      {/* Top Bar: Back, Chatbot shortcut & Print */}
      <div className="flex items-center justify-between gap-3 pb-3 border-b border-[#ded9cc] dark:border-white/[0.08]">
        <div className="flex items-center gap-3">
          <button
            onClick={onBack}
            className="p-1.5 rounded-sm bg-[#ffffff] dark:bg-[#1a1c22] hover:bg-[#edebe4] dark:hover:bg-[#23262f] border border-[#ded9cc] dark:border-white/[0.1] text-[#4b4e57] dark:text-[#a5abb8] active:scale-[0.98] transition-all duration-200 ease-out cursor-pointer"
            title="Back to Past Requests"
          >
            <ArrowLeft className="w-4 h-4" />
          </button>
          <div>
            <div className="font-mono text-[10px] tracking-wider uppercase text-[#737067] dark:text-[#888d9c]">
              Forensic Telemetry // Wireframe Flow Step 04
            </div>
            <h2 className="text-xl font-bold tracking-tight text-[#18191c] dark:text-[#edebe6]">
              Detailed Audit Report
            </h2>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={() => onOpenChatbot(request)}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-sm bg-[#ffffff] dark:bg-[#1a1c22] hover:bg-[#edebe4] dark:hover:bg-[#23262f] text-[#18191c] dark:text-[#edebe6] text-xs font-semibold border border-[#ded9cc] dark:border-white/[0.12] active:scale-[0.98] transition-all duration-200 ease-out cursor-pointer shadow-micro"
          >
            <MessageSquare className="w-3.5 h-3.5 text-petrol-600 dark:text-petrol-400" />
            <span className="hidden sm:inline">Ask AI Analyst</span>
          </button>

          {/* Blue [ PRINT ] button matching Wireframe */}
          <button
            onClick={handlePrint}
            className="flex items-center gap-1.5 px-3.5 py-1.5 rounded-sm bg-[#1e3a5f] hover:bg-[#162d4a] text-white text-xs font-bold shadow-micro border border-[#2b4c77] active:scale-[0.98] transition-all duration-200 ease-out cursor-pointer"
          >
            <Printer className="w-3.5 h-3.5" />
            <span>PRINT</span>
          </button>
        </div>
      </div>

      {/* Header Fields matching Wireframe: "Date: dd/mm/yyyy", "Description: xxxx" */}
      <div className="cyber-card p-5 sm:p-6 rounded-md space-y-5 border">
        
        <div className="grid grid-cols-1 sm:grid-cols-4 gap-4 pb-4 border-b border-[#ded9cc] dark:border-white/[0.08]">
          <div>
            <span className="text-[10px] font-mono uppercase tracking-wider text-[#7e7b72] dark:text-[#7d8291] block">
              Assessment Date
            </span>
            <div className="text-sm font-bold font-mono text-[#18191c] dark:text-[#edebe6] mt-0.5">
              {request.date}
            </div>
          </div>

          <div className="sm:col-span-2">
            <span className="text-[10px] font-mono uppercase tracking-wider text-[#7e7b72] dark:text-[#7d8291] block">
              Description & Directive
            </span>
            <div className="text-sm font-bold text-[#18191c] dark:text-[#edebe6] mt-0.5">
              {request.description}
            </div>
          </div>

          <div>
            <span className="text-[10px] font-mono uppercase tracking-wider text-[#7e7b72] dark:text-[#7d8291] block">
              Target Scope
            </span>
            <div className="text-sm font-mono font-bold text-[#18191c] dark:text-[#edebe6] mt-0.5">
              {request.targetCount} Verified Seats
            </div>
          </div>
        </div>

        {/* Section: Analytics matching Wireframe with Clean Bar Charts */}
        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="text-xs font-mono uppercase tracking-wider font-bold text-[#18191c] dark:text-[#edebe6]">
              Vulnerability Telemetry Analytics
            </h3>
            <span className="text-[11px] font-mono text-[#78756c] dark:text-[#7f8493]">
              AGGREGATED METRICS
            </span>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            
            {/* Metric 1 */}
            <div className="p-3.5 rounded-sm bg-[#edebe4]/40 dark:bg-[#121317] border border-[#ded9cc] dark:border-white/[0.08] space-y-1">
              <span className="text-[11px] font-mono text-[#737067] dark:text-[#888d9c] block">Threat Detection Rate</span>
              <div className="text-2xl font-bold font-mono text-petrol-700 dark:text-petrol-400">
                {request.detectionRate}%
              </div>
              <div className="w-full h-1 bg-[#ded9cc] dark:bg-white/[0.1] rounded-none overflow-hidden mt-1">
                <div className="h-full bg-petrol-700 dark:bg-petrol-500" style={{ width: `${request.detectionRate}%` }} />
              </div>
            </div>

            {/* Metric 2 */}
            <div className="p-3.5 rounded-sm bg-[#edebe4]/40 dark:bg-[#121317] border border-[#ded9cc] dark:border-white/[0.08] space-y-1">
              <span className="text-[11px] font-mono text-[#737067] dark:text-[#888d9c] block">Compromise Rate</span>
              <div className="text-2xl font-bold font-mono text-crimson-600 dark:text-crimson-400">
                {request.compromiseRate}%
              </div>
              <div className="w-full h-1 bg-[#ded9cc] dark:bg-white/[0.1] rounded-none overflow-hidden mt-1">
                <div className="h-full bg-crimson-600 dark:bg-crimson-500" style={{ width: `${request.compromiseRate}%` }} />
              </div>
            </div>

            {/* Metric 3 */}
            <div className="p-3.5 rounded-sm bg-[#edebe4]/40 dark:bg-[#121317] border border-[#ded9cc] dark:border-white/[0.08] space-y-1">
              <span className="text-[11px] font-mono text-[#737067] dark:text-[#888d9c] block">Mean Reaction Time</span>
              <div className="text-2xl font-bold font-mono text-[#18191c] dark:text-[#edebe6]">
                {request.avgResponseTimeSec}s
              </div>
              <span className="text-[10px] font-mono text-sage-700 dark:text-sage-400 block">
                SOC alerted within threshold
              </span>
            </div>

          </div>
        </div>
      </div>

      {/* Section: Call Recordings matching Wireframe */}
      {/* "Call Recordings: Name | Time | Play | Download" */}
      <div className="cyber-card p-5 sm:p-6 rounded-md space-y-4 border">
        <div className="flex items-center justify-between pb-2 border-b border-[#ded9cc] dark:border-white/[0.08]">
          <div className="flex items-center gap-2">
            <PhoneCall className="w-4 h-4 text-petrol-700 dark:text-petrol-400" />
            <h3 className="text-xs font-mono uppercase tracking-wider font-bold text-[#18191c] dark:text-[#edebe6]">
              Synthesized Voice Vishing Recordings ({request.callRecordings.length})
            </h3>
          </div>
          <span className="text-[11px] font-mono text-[#78756c] dark:text-[#7f8493]">
            IVR PROTOCOL v4.2
          </span>
        </div>

        {request.callRecordings.length > 0 ? (
          <div className="overflow-x-auto border border-[#ded9cc] dark:border-white/[0.08] rounded-sm">
            <table className="w-full text-left text-xs">
              <thead className="bg-[#edebe4]/60 dark:bg-[#121317] border-b border-[#ded9cc] dark:border-white/[0.08] text-[#78756c] dark:text-[#7f8493] uppercase font-mono text-[10px] tracking-wider">
                <tr>
                  <th className="py-2 px-3">Subject Name</th>
                  <th className="py-2 px-3">Time & Duration</th>
                  <th className="py-2 px-3">Scenario & Defensive Evaluation</th>
                  <th className="py-2 px-3 text-center">Audio Play</th>
                  <th className="py-2 px-3 text-right">Transcript</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#ded9cc]/60 dark:divide-white/[0.04]">
                {request.callRecordings.map((rec) => {
                  const isPlaying = playingAudioId === rec.id;
                  const isCompromised = rec.status === 'Compromised';

                  return (
                    <tr key={rec.id} className="hover:bg-[#edebe4]/30 dark:hover:bg-white/[0.02] transition-colors">
                      <td className="py-2.5 px-3">
                        <div className="font-semibold text-[#18191c] dark:text-[#edebe6]">{rec.name}</div>
                        <div className="text-[10px] font-mono text-[#737067] dark:text-[#888d9c]">{rec.phone}</div>
                      </td>

                      <td className="py-2.5 px-3 font-mono text-[#5f636f] dark:text-[#9ea3b1]">
                        {rec.time} ({rec.duration})
                      </td>

                      <td className="py-2.5 px-3">
                        <span className={`px-2 py-0.5 rounded-sm text-[10px] font-mono uppercase tracking-wider font-semibold border ${
                          isCompromised
                            ? 'bg-crimson-50 dark:bg-crimson-950/40 text-crimson-700 dark:text-crimson-300 border-crimson-200 dark:border-crimson-800'
                            : 'bg-sage-50 dark:bg-sage-950/40 text-sage-800 dark:text-sage-300 border-sage-300 dark:border-sage-800'
                        }`}>
                          {rec.status}
                        </span>
                        <div className="text-[11px] text-[#737067] dark:text-[#888d9c] mt-0.5">{rec.scenario}</div>
                      </td>

                      {/* Play Action matching Wireframe */}
                      <td className="py-2.5 px-3 text-center">
                        <button
                          type="button"
                          onClick={() => handlePlayAudio(rec)}
                          className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-sm text-xs font-semibold active:scale-[0.98] transition-all duration-200 ease-out cursor-pointer ${
                            isPlaying
                              ? 'bg-crimson-700 text-white'
                              : 'bg-[#ffffff] dark:bg-[#1a1c22] hover:bg-[#edebe4] dark:hover:bg-[#23262f] text-[#18191c] dark:text-[#edebe6] border border-[#ded9cc] dark:border-white/[0.12]'
                          }`}
                        >
                          {isPlaying ? <Pause className="w-3 h-3" /> : <Play className="w-3 h-3 text-petrol-600 dark:text-petrol-400" />}
                          <span>{isPlaying ? 'Streaming' : 'Play'}</span>
                        </button>
                      </td>

                      {/* Download Action matching Wireframe */}
                      <td className="py-2.5 px-3 text-right">
                        <button
                          type="button"
                          onClick={() => handleDownloadTranscript(rec)}
                          className="inline-flex items-center gap-1 text-[#636773] dark:text-[#8f94a3] hover:text-[#18191c] dark:hover:text-[#edebe6] p-1 rounded-sm hover:bg-[#edebe4] dark:hover:bg-white/[0.04] active:scale-[0.98] transition-all font-mono text-[11px]"
                          title="Download Audio Transcript"
                        >
                          <Download className="w-3.5 h-3.5" />
                          <span className="hidden sm:inline">TXT</span>
                        </button>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="p-4 text-center text-xs text-[#737067] dark:text-[#888d9c] font-mono">
            No voice recordings logged for this assessment batch.
          </div>
        )}
      </div>

      {/* Section: Mails Sent matching Wireframe */}
      {/* Individual cards with: Name | Time | Email | Content | Response | Reported */}
      <div className="space-y-3">
        <div className="flex items-center justify-between pb-1">
          <div className="flex items-center gap-2">
            <Mail className="w-4 h-4 text-petrol-700 dark:text-petrol-400" />
            <h3 className="text-xs font-mono uppercase tracking-wider font-bold text-[#18191c] dark:text-[#edebe6]">
              Dispatched Simulation Payloads ({request.mailsSent.length})
            </h3>
          </div>
          <span className="text-[11px] font-mono text-[#78756c] dark:text-[#7f8493]">
            EMAIL VECTOR LOGS
          </span>
        </div>

        <div className="space-y-3">
          {request.mailsSent.map((mail) => {
            const isCredentials = mail.response === 'Credentials Submitted';
            const isClicked = mail.response === 'Link Clicked';

            return (
              /* Outlined card matching wireframe */
              <div
                key={mail.id}
                className="cyber-card p-4 sm:p-5 rounded-md border space-y-3 hover:border-petrol-600/30 transition-all"
              >
                {/* Row 1: Name, Time, Email */}
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 pb-2.5 border-b border-[#ded9cc] dark:border-white/[0.08]">
                  <div className="flex items-center gap-3">
                    <span className="font-bold text-[#18191c] dark:text-[#edebe6] text-xs">
                      {mail.name}
                    </span>
                    <span className="text-xs font-mono text-petrol-700 dark:text-petrol-400">
                      {mail.email}
                    </span>
                  </div>

                  <span className="text-[11px] font-mono text-[#78756c] dark:text-[#7f8493]">
                    Dispatched: {mail.time}
                  </span>
                </div>

                {/* Subject & Content matching Wireframe */}
                <div className="space-y-1">
                  <div className="text-xs font-semibold text-[#18191c] dark:text-[#edebe6]">
                    Subject: <span className="font-normal">{mail.subject}</span>
                  </div>
                  <p className="text-xs text-[#5f636f] dark:text-[#9ea3b1] leading-relaxed bg-[#edebe4]/40 dark:bg-[#121317] p-3 rounded-sm border border-[#ded9cc] dark:border-white/[0.06] font-mono text-[11px]">
                    {mail.content}
                  </p>
                </div>

                {/* Row 3: Response & Reported status matching Wireframe */}
                <div className="flex flex-wrap items-center justify-between gap-2 pt-1 font-mono text-xs">
                  <div className="flex items-center gap-2">
                    <span className="text-[11px] text-[#737067] dark:text-[#888d9c]">Reaction:</span>
                    <span className={`px-2 py-0.5 rounded-sm text-[10px] font-semibold border ${
                      isCredentials
                        ? 'bg-crimson-50 dark:bg-crimson-950/40 text-crimson-700 dark:text-crimson-300 border-crimson-200 dark:border-crimson-800'
                        : isClicked
                        ? 'bg-amberwarm-50 dark:bg-amberwarm-950/40 text-amberwarm-800 dark:text-amberwarm-300 border-amberwarm-200 dark:border-amberwarm-800'
                        : 'bg-[#edebe4] dark:bg-[#1f2229] text-[#18191c] dark:text-[#edebe6] border-[#ded9cc] dark:border-white/[0.08]'
                    }`}>
                      {mail.response}
                    </span>
                  </div>

                  <div className="flex items-center gap-2">
                    <span className="text-[11px] text-[#737067] dark:text-[#888d9c]">SOC PhishAlert:</span>
                    <span className={`px-2 py-0.5 rounded-sm text-[10px] font-semibold border ${
                      mail.reported
                        ? 'bg-sage-50 dark:bg-sage-950/40 text-sage-800 dark:text-sage-300 border-sage-300 dark:border-sage-800'
                        : 'bg-[#edebe4] dark:bg-[#1f2229] text-[#78756c] dark:text-[#7f8493] border-[#ded9cc] dark:border-white/[0.08]'
                    }`}>
                      {mail.reported ? '✓ Reported to SOC' : '✗ Unreported'}
                    </span>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Blue [ PRINT ] button at bottom matching Wireframe */}
      <div className="flex justify-center pt-2 pb-6">
        <button
          onClick={handlePrint}
          className="px-6 py-2.5 rounded-sm bg-[#1e3a5f] hover:bg-[#162d4a] text-white font-bold text-xs shadow-micro border border-[#2b4c77] active:scale-[0.98] transition-all duration-200 ease-out flex items-center gap-2 cursor-pointer"
        >
          <Printer className="w-3.5 h-3.5" />
          <span>PRINT AUDIT REPORT</span>
        </button>
      </div>
    </div>
  );
};
