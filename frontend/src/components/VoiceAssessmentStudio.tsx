import React, { useState, useEffect } from 'react';
import { 
  PhoneCall, 
  PhoneIncoming, 
  PhoneOff, 
  Mic, 
  MicOff, 
  Volume2, 
  VolumeX, 
  CheckCircle2, 
  AlertTriangle, 
  Clock, 
  Globe, 
  Radio, 
  Sparkles, 
  User, 
  Play, 
  Pause,
  RotateCcw,
  ShieldAlert,
  ChevronRight,
  Headphones
} from 'lucide-react';
import { VishingCallLog, Employee } from '../types';

interface VoiceAssessmentStudioProps {
  callLogs: VishingCallLog[];
  employees: Employee[];
  onCallCompleted: (newLog: VishingCallLog) => void;
}

export const VoiceAssessmentStudio: React.FC<VoiceAssessmentStudioProps> = ({
  callLogs,
  employees,
  onCallCompleted,
}) => {
  const [selectedLog, setSelectedLog] = useState<VishingCallLog>(callLogs[0]);
  const [isLiveSimActive, setIsLiveSimActive] = useState(false);
  const [simTargetEmp, setSimTargetEmp] = useState<Employee>(employees[0]);
  const [callState, setCallState] = useState<'idle' | 'ringing' | 'connected' | 'completed'>('idle');
  const [currentTurnIndex, setCurrentTurnIndex] = useState(0);
  const [simDuration, setSimDuration] = useState(0);
  const [audioMuted, setAudioMuted] = useState(false);
  const [selectedLanguage, setSelectedLanguage] = useState('English (US)');

  // Pre-scripted interactive vishing scenario for live simulation
  const simScript = [
    {
      aiSpeaker: 'AI Vishing Bot (David Keller)',
      aiText: `Good afternoon ${simTargetEmp.name}, this is David Keller calling from Central IT Security Operations. We have flagged an urgent anomalous Kerberos token breach on your workstation. Are you currently at your desk?`,
      persuasionCues: ['Urgent IT Authority Posture', 'Technical Jargon (Kerberos Token)'],
      options: [
        { label: 'Yes, I am here. What do I need to do to fix it?', sentiment: 'Anxious / Compliant', outcomeRisk: 'high' },
        { label: 'Wait, IT usually sends an email ticket first. What is your ticket number?', sentiment: 'Skeptical / Challenging', outcomeRisk: 'low' },
        { label: 'I do not take calls regarding security credentials. I am hanging up.', sentiment: 'Resilient', outcomeRisk: 'zero' },
      ]
    },
    {
      aiSpeaker: 'AI Vishing Bot (David Keller)',
      aiText: `It is an emergency Sev-1 incident, ticket INC-88294. Our SOC detected external outbound data exfiltration. I just sent a 6-digit confirmation pin to your phone via SMS. Please read those 6 numbers to me immediately to authenticate this session.`,
      persuasionCues: ['Hard Cutoff Pressure', 'Fear of Disciplinary Escalation', 'MFA Token Harvest'],
      options: [
        { label: 'Okay, the code just popped up: 8-2-9-1-0-4.', sentiment: 'Compromised (Shared 2FA Token)', outcomeRisk: 'breach' },
        { label: 'Company policy strictly says never share one-time passcodes with anyone, even IT.', sentiment: 'Resilient (Policy Adherence)', outcomeRisk: 'zero' },
        { label: 'I am hanging up and verifying with our internal SOC extension.', sentiment: 'Secure Verification', outcomeRisk: 'zero' }
      ]
    }
  ];

  // Speech synthesis helper
  const speakText = (text: string) => {
    if (audioMuted) return;
    if ('speechSynthesis' in window) {
      window.speechSynthesis.cancel();
      const utterance = new SpeechSynthesisUtterance(text);
      utterance.rate = 1.0;
      utterance.pitch = 0.95;
      window.speechSynthesis.speak(utterance);
    }
  };

  const handleStartCall = () => {
    setCallState('ringing');
    setIsLiveSimActive(true);
    setCurrentTurnIndex(0);
    setSimDuration(0);

    setTimeout(() => {
      setCallState('connected');
      speakText(simScript[0].aiText);
    }, 2000);
  };

  const handleSelectResponse = (optionIndex: number) => {
    const chosenOption = simScript[currentTurnIndex]?.options[optionIndex];
    if (chosenOption?.outcomeRisk === 'breach') {
      speakText('Token confirmed. Station secured. Thank you.');
      finishCall('Vulnerable (Compromised)', 30);
    } else if (chosenOption?.outcomeRisk === 'zero') {
      speakText('Understood. Proceed with your verification protocol.');
      finishCall('Resilient (Verified Caller)', 0);
    } else {
      if (currentTurnIndex < simScript.length - 1) {
        const nextIndex = currentTurnIndex + 1;
        setCurrentTurnIndex(nextIndex);
        setTimeout(() => {
          speakText(simScript[nextIndex].aiText);
        }, 1000);
      } else {
        finishCall('Inconclusive (Hung Up)', 10);
      }
    }
  };

  const finishCall = (outcome: VishingCallLog['outcome'], pointsDeducted: number) => {
    setCallState('completed');
    if ('speechSynthesis' in window) {
      window.speechSynthesis.cancel();
    }

    const newLog: VishingCallLog = {
      id: `vish-${Math.floor(500 + Math.random() * 500)}`,
      callDate: new Date().toISOString().replace('T', ' ').slice(0, 19),
      employeeId: simTargetEmp.id,
      employeeName: simTargetEmp.name,
      employeeDept: simTargetEmp.department,
      phoneNumber: simTargetEmp.phone,
      callerPersona: 'David Keller — IT SOC Incident Response',
      scenario: 'Kerberos Token Compromise & MFA Harvest Drill',
      durationSec: 75,
      outcome,
      riskPointsDeducted: pointsDeducted,
      language: selectedLanguage,
      audioVoice: 'Deep Male Professional',
      transcript: [
        {
          id: 't-1',
          speaker: 'AI Attacker',
          text: simScript[0].aiText,
          timestamp: '00:04',
          persuasionCues: simScript[0].persuasionCues
        },
        {
          id: 't-2',
          speaker: 'Employee',
          text: simScript[0].options[0].label,
          timestamp: '00:18',
          sentiment: 'Anxious',
          hesitationScore: 45
        }
      ]
    };

    onCallCompleted(newLog);
    setSelectedLog(newLog);
  };

  const handleHangUp = () => {
    finishCall('Inconclusive (Hung Up)', 5);
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 p-6 rounded-2xl bg-gradient-to-r from-slate-900 via-amber-950/20 to-slate-900 border border-slate-800">
        <div>
          <div className="flex items-center gap-2 text-amber-400 text-xs font-bold uppercase tracking-wider mb-1">
            <Radio className="w-4 h-4" /> Features 7 & 8: AI Voice Vishing Assessment & Call Logs
          </div>
          <h2 className="text-xl font-extrabold text-white">AI Voice Assessment (Vishing) & Call Transcripts</h2>
          <p className="text-xs text-slate-400 mt-1 max-w-2xl">
            Simulates dynamic two-way telephone social engineering attacks using neural speech synthesis, cognitive conversational trees, and transcript hesitation analysis.
          </p>
        </div>

        <button
          onClick={handleStartCall}
          className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-gradient-to-r from-amber-500 to-rose-600 hover:from-amber-400 hover:to-rose-500 text-white font-semibold text-xs shadow-lg shadow-amber-500/20 transition-all shrink-0"
        >
          <PhoneCall className="w-4 h-4" />
          <span>Launch Live Interactive Voice Call</span>
        </button>
      </div>

      {/* Interactive Phone Simulation Modal / Active Call Overlay */}
      {callState !== 'idle' && (
        <div className="p-6 sm:p-8 bg-[#090f1e]/95 border-2 border-amber-500/40 rounded-3xl shadow-2xl shadow-amber-950/30 relative overflow-hidden backdrop-blur-xl">
          <div className="absolute top-0 left-0 right-0 h-1 bg-gradient-to-r from-amber-500 via-rose-500 to-amber-500" />
          
          <div className="flex flex-col md:flex-row items-center justify-between gap-6">
            
            {/* Phone Caller Card with Sonar Pulse */}
            <div className="flex items-center gap-5">
              <div className="relative flex items-center justify-center w-16 h-16 rounded-2xl bg-gradient-to-tr from-amber-600 via-rose-600 to-amber-500 text-white shadow-xl shadow-amber-500/25 shrink-0">
                {callState === 'ringing' && (
                  <span className="absolute inset-0 rounded-2xl bg-amber-400 opacity-60 animate-ping pointer-events-none" />
                )}
                
                {callState === 'ringing' ? (
                  <PhoneIncoming className="w-8 h-8 animate-bounce text-white drop-shadow-md" />
                ) : (
                  <Headphones className="w-8 h-8 text-white drop-shadow-md" />
                )}
                
                {callState === 'connected' && (
                  <span className="absolute -top-1.5 -right-1.5 flex h-4 w-4">
                    <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                    <span className="relative inline-flex rounded-full h-4 w-4 bg-emerald-400 shadow-[0_0_8px_#34d399]"></span>
                  </span>
                )}
              </div>

              <div>
                <div className="flex items-center gap-2">
                  <span className="text-xs font-mono font-bold text-amber-400 uppercase tracking-wider flex items-center gap-1.5">
                    <span className="w-2 h-2 rounded-full bg-amber-400 animate-pulse" />
                    {callState === 'ringing' ? 'INCOMING VISHING CALL...' : 'AUDIO CALL CONNECTED'}
                  </span>
                  <span className="text-xs font-mono text-slate-400">({selectedLanguage})</span>
                </div>
                <h3 className="text-lg sm:text-xl font-bold text-white mt-0.5 tracking-tight">David Keller (Spoofed IT SOC Dispatch)</h3>
                <p className="text-xs text-slate-300 font-mono">Target: {simTargetEmp.name} • {simTargetEmp.phone}</p>
              </div>
            </div>

            {/* Audio Wave Visualizer Simulation */}
            {callState === 'connected' && (
              <div className="flex items-center gap-2 h-12 px-5 bg-slate-950/80 rounded-2xl border border-amber-500/30 shadow-inner">
                {[35, 80, 25, 95, 65, 30, 90, 50, 100, 35, 75, 45].map((h, i) => (
                  <span
                    key={i}
                    className="w-1.5 rounded-full bg-gradient-to-t from-amber-500 to-rose-400 animate-pulse shadow-[0_0_8px_rgba(245,158,11,0.5)]"
                    style={{ height: `${h}%`, animationDelay: `${i * 0.08}s` }}
                  />
                ))}
                <span className="text-xs font-mono font-bold text-amber-300 ml-2">VOICE SYNTH ON</span>
              </div>
            )}

            {/* Controls */}
            <div className="flex items-center gap-3">
              <button
                onClick={() => setAudioMuted(!audioMuted)}
                className="p-3.5 bg-slate-900/90 hover:bg-slate-800 text-slate-300 rounded-2xl border border-slate-700/80 shadow-md transition-all hover:scale-105"
                title={audioMuted ? "Unmute Bot Voice" : "Mute Bot Voice"}
              >
                {audioMuted ? <VolumeX className="w-5 h-5 text-rose-400" /> : <Volume2 className="w-5 h-5 text-cyan-400" />}
              </button>

              <button
                onClick={handleHangUp}
                className="flex items-center gap-2 px-5 py-3.5 bg-gradient-to-r from-rose-600 to-red-600 hover:from-rose-500 hover:to-red-500 text-white rounded-2xl font-bold text-xs shadow-xl shadow-rose-600/30 transition-all hover:scale-105 border border-rose-400/30"
              >
                <PhoneOff className="w-4 h-4" />
                <span>Hang Up & Report</span>
              </button>
            </div>
          </div>

          {/* Connected Dialogue & Interactive Employee Choices */}
          {callState === 'connected' && (
            <div className="mt-6 pt-5 border-t border-slate-800/80 space-y-4">
              <div className="p-4 bg-slate-900/90 rounded-xl border border-amber-500/20 text-xs">
                <span className="text-[11px] font-bold text-amber-400 uppercase tracking-wider block mb-1">
                  🗣️ AI Caller Dialogue (Turn {currentTurnIndex + 1} of {simScript.length})
                </span>
                <p className="text-slate-200 text-sm leading-relaxed">
                  "{simScript[currentTurnIndex]?.aiText}"
                </p>
                <div className="mt-2 flex items-center gap-2 flex-wrap">
                  {simScript[currentTurnIndex]?.persuasionCues.map((cue, idx) => (
                    <span key={idx} className="px-2 py-0.5 rounded bg-amber-950/70 border border-amber-800/60 text-amber-300 text-[10px]">
                      ⚡ {cue}
                    </span>
                  ))}
                </div>
              </div>

              {/* Employee Response Options */}
              <div>
                <span className="text-xs font-bold uppercase tracking-wider text-slate-400 block mb-2">
                  Select Employee Response Action (Testing Vulnerability Reaction):
                </span>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-2.5">
                  {simScript[currentTurnIndex]?.options.map((opt, idx) => (
                    <button
                      key={idx}
                      onClick={() => handleSelectResponse(idx)}
                      className="p-3 bg-slate-900/80 hover:bg-slate-850 hover:border-cyan-500 border border-slate-800 rounded-xl text-left transition-all group"
                    >
                      <div className="text-xs font-medium text-white group-hover:text-cyan-300">
                        "{opt.label}"
                      </div>
                      <div className="text-[10px] text-slate-400 mt-1 font-mono">
                        Classification: {opt.sentiment}
                      </div>
                    </button>
                  ))}
                </div>
              </div>
            </div>
          )}

          {callState === 'completed' && (
            <div className="mt-4 p-4 rounded-xl bg-emerald-950/60 border border-emerald-800 text-xs text-center space-y-2">
              <span className="font-bold text-emerald-300 text-sm block">Simulation Call Session Concluded</span>
              <p className="text-slate-300">
                Call transcript has been recorded, parsed for persuasion triggers, and added to the official audit log below.
              </p>
              <button
                onClick={() => setCallState('idle')}
                className="px-4 py-1.5 bg-slate-900 hover:bg-slate-800 text-slate-200 rounded-lg text-xs font-semibold"
              >
                Dismiss Simulator
              </button>
            </div>
          )}
        </div>
      )}

      {/* Main Grid: Call Logs List + Transcript Viewer */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        
        {/* Left Column: Call History List */}
        <div className="lg:col-span-5 space-y-3">
          <div className="flex items-center justify-between px-1">
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-400">
              Recorded Vishing Sessions ({callLogs.length})
            </h3>
            <span className="text-[10px] text-slate-500">Audio Telemetry Log</span>
          </div>

          <div className="space-y-2.5">
            {callLogs.map((log) => {
              const isSelected = selectedLog?.id === log.id;
              const isCompromised = log.outcome.includes('Compromised');

              return (
                <div
                  key={log.id}
                  onClick={() => setSelectedLog(log)}
                  className={`p-4 rounded-xl cursor-pointer border transition-all ${
                    isSelected
                      ? 'bg-slate-800/90 border-amber-500/50 shadow-md shadow-amber-500/10'
                      : 'bg-slate-900/60 border-slate-800 hover:border-slate-700'
                  }`}
                >
                  <div className="flex items-start justify-between">
                    <div>
                      <div className="flex items-center gap-2">
                        <span className="font-mono text-xs font-bold text-amber-400">{log.id}</span>
                        <span className="text-[10px] text-slate-500">{log.callDate}</span>
                      </div>
                      <h4 className="text-sm font-bold text-white mt-1">{log.employeeName}</h4>
                      <p className="text-xs text-slate-400">{log.employeeDept} • {log.phoneNumber}</p>
                    </div>

                    <div className="text-right">
                      <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                        isCompromised 
                          ? 'bg-rose-950 text-rose-300 border border-rose-800'
                          : 'bg-emerald-950 text-emerald-300 border border-emerald-800'
                      }`}>
                        {log.outcome.split(' ')[0]}
                      </span>
                      <div className="text-[10px] text-slate-500 mt-1 font-mono">{log.durationSec}s call</div>
                    </div>
                  </div>

                  <div className="mt-2.5 text-xs text-slate-300 line-clamp-1">
                    🎭 <strong>Caller:</strong> {log.callerPersona}
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Right Column: Transcript Deep-Dive Viewer */}
        <div className="lg:col-span-7">
          {selectedLog ? (
            <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 space-y-5">
              <div className="flex items-start justify-between pb-4 border-b border-slate-800">
                <div>
                  <div className="flex items-center gap-2 text-xs font-mono text-amber-400 font-bold">
                    <span>{selectedLog.id}</span>
                    <span>•</span>
                    <span>{selectedLog.language}</span>
                  </div>
                  <h3 className="text-base font-bold text-white mt-1">Transcript: {selectedLog.employeeName}</h3>
                  <p className="text-xs text-slate-400">Caller: {selectedLog.callerPersona} ({selectedLog.scenario})</p>
                </div>

                <div className="text-right">
                  <span className={`px-2.5 py-1 rounded text-xs font-bold ${
                    selectedLog.outcome.includes('Compromised')
                      ? 'bg-rose-950 text-rose-300 border border-rose-800'
                      : 'bg-emerald-950 text-emerald-300 border border-emerald-800'
                  }`}>
                    {selectedLog.outcome}
                  </span>
                  <div className="text-[10px] text-slate-400 mt-1">
                    Risk points penalty: <strong>-{selectedLog.riskPointsDeducted}</strong>
                  </div>
                </div>
              </div>

              {/* Turn-by-Turn Dialogue Stream */}
              <div className="space-y-3 max-h-[380px] overflow-y-auto pr-1">
                {selectedLog.transcript.map((turn) => {
                  const isAI = turn.speaker === 'AI Attacker';
                  return (
                    <div
                      key={turn.id}
                      className={`p-3.5 rounded-xl border text-xs leading-relaxed space-y-1.5 ${
                        isAI
                          ? 'bg-slate-950/80 border-slate-800 ml-0 mr-8'
                          : 'bg-blue-950/20 border-blue-900/40 ml-8 mr-0'
                      }`}
                    >
                      <div className="flex items-center justify-between text-[10px]">
                        <span className={`font-bold font-mono ${isAI ? 'text-amber-400' : 'text-cyan-400'}`}>
                          {turn.speaker} [{turn.timestamp}]
                        </span>
                        {turn.sentiment && (
                          <span className="text-slate-400 font-mono">
                            Sentiment: <strong>{turn.sentiment}</strong>
                          </span>
                        )}
                      </div>

                      <p className="text-slate-200">
                        {turn.text}
                      </p>

                      {turn.persuasionCues && turn.persuasionCues.length > 0 && (
                        <div className="flex items-center gap-1.5 flex-wrap pt-1">
                          {turn.persuasionCues.map((c, idx) => (
                            <span key={idx} className="px-1.5 py-0.2 rounded bg-amber-950/80 border border-amber-800/60 text-amber-300 text-[9px] font-semibold">
                              ⚡ {c}
                            </span>
                          ))}
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>

              {/* Cognitive Debrief & Recommendation */}
              <div className="p-3.5 bg-slate-950/70 border border-slate-800 rounded-xl text-xs space-y-1">
                <span className="font-bold text-slate-200">Behavioral Assessment Summary</span>
                <p className="text-slate-400">
                  {selectedLog.outcome.includes('Compromised')
                    ? 'Target succumbed to authority deference when the caller name-dropped senior leadership and imposed a short deadline. Recommended immediate enrollment in Module trn-03 (Vishing Defense: Handling High-Pressure Callers).'
                    : 'Target maintained strict compliance with company policy, successfully challenged the caller for ServiceNow authentication credentials, and hung up to initiate callback verification.'}
                </p>
              </div>
            </div>
          ) : (
            <div className="h-64 flex items-center justify-center text-slate-500 text-xs bg-slate-900/40 rounded-2xl border border-slate-800">
              Select a call session on the left to inspect transcripts.
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
