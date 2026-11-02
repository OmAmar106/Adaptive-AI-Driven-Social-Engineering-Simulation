import React, { useState } from 'react';
import { 
  ArrowLeft, 
  Printer, 
  Play, 
  Pause, 
  Download, 
  Volume2, 
  Mail, 
  PhoneCall, 
  CheckCircle2, 
  AlertTriangle, 
  ShieldCheck, 
  Clock, 
  Calendar,
  MessageSquare,
  Sparkles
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
    const text = `VISHING CALL TRANSCRIPT\nDate: ${request.date}\nTarget: ${rec.name} (${rec.phone})\nDuration: ${rec.duration}\nScenario: ${rec.scenario}\nOutcome: ${rec.status}\n\nTranscript Content:\n${rec.scriptText}`;
    const blob = new Blob([text], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `call-transcript-${rec.name.toLowerCase().replace(/\s+/g, '-')}.txt`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const handlePrint = () => {
    window.print();
  };

  return (
    <div className="max-w-4xl mx-auto space-y-8 py-4">
      
      {/* Top Bar with Back, Chatbot shortcut & Print */}
      <div className="flex items-center justify-between gap-4 pb-2 border-b border-slate-200 dark:border-slate-800">
        <div className="flex items-center gap-3">
          <button
            onClick={onBack}
            className="p-2 rounded-xl bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-300 transition-colors"
          >
            <ArrowLeft className="w-4 h-4" />
          </button>
          <div>
            <span className="text-[11px] font-bold uppercase tracking-wider text-cyan-600 dark:text-cyan-400">
              Audit Telemetry & Assessment
            </span>
            <h2 className="text-xl sm:text-2xl font-black text-slate-900 dark:text-white">
              Detailed Report
            </h2>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={() => onOpenChatbot(request)}
            className="flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-indigo-50 dark:bg-indigo-950/60 hover:bg-indigo-100 text-indigo-700 dark:text-indigo-300 text-xs font-bold border border-indigo-200 dark:border-indigo-800 transition-colors shadow-sm"
          >
            <MessageSquare className="w-3.5 h-3.5" />
            <span>Ask Chatbot</span>
          </button>

          {/* Blue [ PRINT ] button matching the bottom wireframe button */}
          <button
            onClick={handlePrint}
            className="flex items-center gap-1.5 px-4 py-2 rounded-xl bg-blue-600 hover:bg-blue-500 text-white text-xs font-bold shadow-md shadow-blue-600/30 transition-all cursor-pointer"
          >
            <Printer className="w-3.5 h-3.5" />
            <span>PRINT</span>
          </button>
        </div>
      </div>

      {/* Header Fields matching Image 2: "Date: dd/mm/yyyy", "Description: xxxx" */}
      <div className="cyber-card p-6 rounded-3xl space-y-4">
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <div>
            <span className="text-[10px] font-bold uppercase tracking-wider text-slate-500 block">Date</span>
            <div className="text-base font-bold font-mono text-slate-900 dark:text-white mt-0.5">
              📅 {request.date}
            </div>
          </div>

          <div className="sm:col-span-2">
            <span className="text-[10px] font-bold uppercase tracking-wider text-slate-500 block">Description</span>
            <div className="text-base font-bold text-slate-900 dark:text-white mt-0.5">
              {request.description}
            </div>
          </div>
        </div>

        {/* Section: Analytics matching Image 2 with bar charts */}
        <div className="pt-4 border-t border-slate-200 dark:border-slate-800 space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-bold text-blue-600 dark:text-blue-400 uppercase tracking-wider">
              Analytics
            </h3>
            <span className="text-xs text-slate-500 font-mono">Scope: {request.targetCount} targets</span>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            <div className="p-4 rounded-2xl bg-slate-50 dark:bg-slate-950/70 border border-slate-200 dark:border-slate-800 space-y-1">
              <span className="text-xs text-slate-500">Threat Detection Rate</span>
              <div className="text-2xl font-black font-mono text-cyan-600 dark:text-cyan-400">
                {request.detectionRate}%
              </div>
              <div className="w-full h-1.5 bg-slate-200 dark:bg-slate-800 rounded-full overflow-hidden mt-1">
                <div className="h-full bg-cyan-500 rounded-full" style={{ width: `${request.detectionRate}%` }} />
              </div>
            </div>

            <div className="p-4 rounded-2xl bg-slate-50 dark:bg-slate-950/70 border border-slate-200 dark:border-slate-800 space-y-1">
              <span className="text-xs text-slate-500">Compromise Rate</span>
              <div className="text-2xl font-black font-mono text-rose-600 dark:text-rose-400">
                {request.compromiseRate}%
              </div>
              <div className="w-full h-1.5 bg-slate-200 dark:bg-slate-800 rounded-full overflow-hidden mt-1">
                <div className="h-full bg-rose-500 rounded-full" style={{ width: `${request.compromiseRate}%` }} />
              </div>
            </div>

            <div className="p-4 rounded-2xl bg-slate-50 dark:bg-slate-950/70 border border-slate-200 dark:border-slate-800 space-y-1">
              <span className="text-xs text-slate-500">Avg Time to React</span>
              <div className="text-2xl font-black font-mono text-amber-600 dark:text-amber-400">
                {request.avgResponseTimeSec}s
              </div>
              <span className="text-[10px] text-emerald-600 dark:text-emerald-400">SOC informed rapidly</span>
            </div>
          </div>
        </div>
      </div>

      {/* Section: Call Recordings matching Image 2 */}
      {/* "Call Recordings: Name | Time | Play | Download" */}
      <div className="cyber-card p-6 rounded-3xl space-y-4">
        <div className="flex items-center justify-between pb-2 border-b border-slate-200 dark:border-slate-800">
          <div className="flex items-center gap-2">
            <PhoneCall className="w-4 h-4 text-emerald-600 dark:text-emerald-400" />
            <h3 className="text-sm font-bold text-slate-900 dark:text-white uppercase tracking-wider">
              Call Recordings ({request.callRecordings.length})
            </h3>
          </div>
          <span className="text-xs text-slate-500 font-mono">Audio Telemetry</span>
        </div>

        {request.callRecordings.length > 0 ? (
          <div className="overflow-x-auto border border-slate-200 dark:border-slate-800 rounded-2xl">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50 dark:bg-slate-950/80 border-b border-slate-200 dark:border-slate-800 text-slate-500 uppercase tracking-wider font-semibold">
                <tr>
                  <th className="py-2.5 px-3">Name</th>
                  <th className="py-2.5 px-3">Time</th>
                  <th className="py-2.5 px-3">Scenario & Status</th>
                  <th className="py-2.5 px-3 text-center">Play</th>
                  <th className="py-2.5 px-3 text-right">Download</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200 dark:divide-slate-800">
                {request.callRecordings.map((rec) => {
                  const isPlaying = playingAudioId === rec.id;
                  const isCompromised = rec.status === 'Compromised';

                  return (
                    <tr key={rec.id} className="hover:bg-slate-50/50 dark:hover:bg-slate-900/40">
                      <td className="py-3 px-3">
                        <div className="font-bold text-slate-900 dark:text-white">{rec.name}</div>
                        <div className="text-[10px] text-slate-500 font-mono">{rec.phone}</div>
                      </td>

                      <td className="py-3 px-3 font-mono text-slate-600 dark:text-slate-400">
                        {rec.time} ({rec.duration})
                      </td>

                      <td className="py-3 px-3">
                        <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                          isCompromised
                            ? 'bg-rose-50 dark:bg-rose-950/80 text-rose-700 dark:text-rose-300 border border-rose-300 dark:border-rose-800'
                            : 'bg-emerald-50 dark:bg-emerald-950/80 text-emerald-700 dark:text-emerald-300 border border-emerald-300 dark:border-emerald-800'
                        }`}>
                          {rec.status}
                        </span>
                        <div className="text-[11px] text-slate-500 line-clamp-1 mt-0.5">{rec.scenario}</div>
                      </td>

                      {/* Play Action matching wireframe */}
                      <td className="py-3 px-3 text-center">
                        <button
                          type="button"
                          onClick={() => handlePlayAudio(rec)}
                          className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl font-bold text-xs transition-all shadow-sm ${
                            isPlaying
                              ? 'bg-rose-600 text-white animate-pulse'
                              : 'bg-emerald-50 dark:bg-emerald-950/80 hover:bg-emerald-100 dark:hover:bg-emerald-900 text-emerald-700 dark:text-emerald-300 border border-emerald-300 dark:border-emerald-700'
                          }`}
                        >
                          {isPlaying ? <Pause className="w-3.5 h-3.5" /> : <Play className="w-3.5 h-3.5" />}
                          <span>{isPlaying ? 'Playing...' : 'Play'}</span>
                        </button>
                      </td>

                      {/* Download Action matching wireframe */}
                      <td className="py-3 px-3 text-right">
                        <button
                          type="button"
                          onClick={() => handleDownloadTranscript(rec)}
                          className="inline-flex items-center gap-1 text-slate-600 dark:text-slate-400 hover:text-cyan-600 dark:hover:text-cyan-400 p-1.5 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors"
                          title="Download Audio Transcript"
                        >
                          <Download className="w-3.5 h-3.5" />
                          <span className="hidden sm:inline">Download</span>
                        </button>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="p-6 text-center text-xs text-slate-500">
            No voice recordings for this assessment.
          </div>
        )}
      </div>

      {/* Section: Mails Sent matching Image 2 */}
      {/* Individual cards with: Name | Time | Email | Content | Response | Reported */}
      <div className="space-y-4">
        <div className="flex items-center justify-between px-1">
          <div className="flex items-center gap-2">
            <Mail className="w-4 h-4 text-rose-600 dark:text-rose-400" />
            <h3 className="text-sm font-bold text-slate-900 dark:text-white uppercase tracking-wider">
              Mails Sent ({request.mailsSent.length})
            </h3>
          </div>
          <span className="text-xs text-slate-500">Dispatched Simulation Payloads</span>
        </div>

        <div className="space-y-3.5">
          {request.mailsSent.map((mail) => {
            const isCredentials = mail.response === 'Credentials Submitted';
            const isClicked = mail.response === 'Link Clicked';

            return (
              /* Outlined card matching Image 2 hand-drawn red outline */
              <div
                key={mail.id}
                className="cyber-card p-5 sm:p-6 rounded-3xl border-2 border-rose-400/40 dark:border-rose-500/30 space-y-3 shadow-md hover:border-rose-500 transition-all"
              >
                {/* Row 1: Name, Time, Email */}
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 pb-2.5 border-b border-slate-200 dark:border-slate-800">
                  <div className="flex items-center gap-3">
                    <div className="font-extrabold text-slate-900 dark:text-white text-sm">
                      {mail.name}
                    </div>
                    <span className="text-xs font-mono text-cyan-600 dark:text-cyan-400">
                      {mail.email}
                    </span>
                  </div>

                  <span className="text-xs font-mono text-slate-500">
                    ⏱️ Dispatched: {mail.time}
                  </span>
                </div>

                {/* Subject & Content matching Image 2 */}
                <div>
                  <div className="text-xs font-bold text-slate-800 dark:text-slate-200">
                    Subject: {mail.subject}
                  </div>
                  <p className="text-xs text-slate-600 dark:text-slate-400 mt-1 leading-relaxed bg-slate-50 dark:bg-slate-950/60 p-3 rounded-xl border border-slate-200 dark:border-slate-800">
                    {mail.content}
                  </p>
                </div>

                {/* Row 3: Response & Reported status matching Image 2 */}
                <div className="flex items-center justify-between pt-2">
                  <div className="flex items-center gap-2">
                    <span className="text-xs font-semibold text-slate-500">Employee Response:</span>
                    <span className={`px-2.5 py-0.5 rounded-full text-[11px] font-bold border ${
                      isCredentials
                        ? 'bg-rose-50 dark:bg-rose-950 text-rose-700 dark:text-rose-300 border-rose-300 dark:border-rose-800'
                        : isClicked
                        ? 'bg-amber-50 dark:bg-amber-950 text-amber-700 dark:text-amber-300 border-amber-300 dark:border-amber-800'
                        : 'bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300 border-slate-300 dark:border-slate-700'
                    }`}>
                      {mail.response}
                    </span>
                  </div>

                  <div className="flex items-center gap-2">
                    <span className="text-xs font-semibold text-slate-500">Reported via PhishAlert:</span>
                    <span className={`px-2.5 py-0.5 rounded-full text-[11px] font-bold border ${
                      mail.reported
                        ? 'bg-emerald-50 dark:bg-emerald-950 text-emerald-700 dark:text-emerald-300 border-emerald-300 dark:border-emerald-800'
                        : 'bg-slate-100 dark:bg-slate-900 text-slate-500 border-slate-300 dark:border-slate-800'
                    }`}>
                      {mail.reported ? '✓ Yes (Reported)' : '✗ Not Reported'}
                    </span>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Blue [ PRINT ] button at bottom matching Image 2 */}
      <div className="flex justify-center pt-4 pb-8">
        <button
          onClick={handlePrint}
          className="px-8 py-3 rounded-2xl bg-blue-600 hover:bg-blue-500 text-white font-extrabold text-sm shadow-xl shadow-blue-600/30 transition-all hover:scale-105 flex items-center gap-2 cursor-pointer"
        >
          <Printer className="w-4 h-4" />
          <span>PRINT AUDIT REPORT</span>
        </button>
      </div>
    </div>
  );
};
