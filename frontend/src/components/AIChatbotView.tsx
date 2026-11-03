import React, { useState } from 'react';
import { 
  Send, 
  Bot, 
  User, 
  ArrowLeft, 
  RotateCcw,
  Terminal,
  Cpu
} from 'lucide-react';
import { WireframePastRequest, ChatMessage } from '../types';

interface AIChatbotViewProps {
  request?: WireframePastRequest;
  onBack: () => void;
}

export const AIChatbotView: React.FC<AIChatbotViewProps> = ({
  request,
  onBack,
}) => {
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: 'msg-1',
      sender: 'ai',
      text: `AegisPhish Behavioral Analyst ready. Inquire about specific staff responses, cognitive susceptibility triggers, or vishing transcription markers from ${request ? `"${request.description}"` : 'the latest audit run'}.`,
      timestamp: 'INITIALIZED'
    }
  ]);
  const [inputText, setInputText] = useState('');
  const [isTyping, setIsTyping] = useState(false);

  const cannedQuestions = [
    "Why did Sarah Jenkins submit credentials in the wire fraud attack?",
    "How did Aisha Al-Mansoor challenge the IT impersonator?",
    "Which department exhibited highest urgency vulnerability?",
    "Summarize audio transcripts and employee hesitation markers"
  ];

  const generateAnswer = (query: string): string => {
    const q = query.toLowerCase();
    if (q.includes('sarah') || q.includes('wire') || q.includes('frankfurt')) {
      return `Target: Sarah Jenkins (Accounts Payable Lead)
Cognitive Exploitation Levers:
1. Authority Deference (Index: 0.72): The pretext spoofed CFO Julian Henderson referencing an urgent board acquisition.
2. Synthetic Urgency (Index: 0.88): A strict 4:00 PM CET deadline induced panic, bypassing standard out-of-band verification.
Action Observed: Clicked link within 42 seconds and submitted credentials on the mock escrow portal without initiating verbal confirmation.
Recommended Intervention: Mandatory dual-channel verification for payment authorizations above ₹1,00,000.`;
    }

    if (q.includes('aisha') || q.includes('entra') || q.includes('caller') || q.includes('challenge')) {
      return `Target: Aisha Al-Mansoor (Legal Counsel)
Defensive Outcome: Exemplary Resilience (Score: 92/100)
• Inbound Voice Vishing: Caller simulated IT Support requesting an Active Directory PIN. Aisha challenged the caller for an internal ServiceNow ticket number within 14 seconds. When the caller escalated pressure, she disconnected in 44 seconds and notified the internal security desk.
• Email Payload: Recognized the typo-squatted domain and engaged the 1-click PhishAlert button in 38 seconds.`;
    }

    if (q.includes('department') || q.includes('urgency') || q.includes('finance')) {
      return `Departmental Vulnerability Distribution:
1. Finance & Accounting: 71.4% compromise rate — high exposure to payment cutoff deadlines and vendor invoice pretexting.
2. Human Resources: 66.7% compromise rate — sensitive to employee grievance and legal escalation notices.
3. Engineering & DevOps: 25.0% compromise rate — resilient to generic phishing, but susceptible to spoofed CI/CD personal access token rotations.`;
    }

    return `Telemetry Analysis for ${request ? request.description : 'Current Cohort'}:
• Detection Rate: ${request ? request.detectionRate : 74}% recognized simulated vectors.
• Hesitation Telemetry: Average speech pause of 420ms before subject complied with or challenged the synthetic voice caller.
• SOC Notification: ${request ? request.avgResponseTimeSec : 104} seconds median elapsed time before first alert dispatch.`;
  };

  const handleSend = (textToSend?: string) => {
    const text = textToSend || inputText;
    if (!text.trim()) return;

    const userMsg: ChatMessage = {
      id: `usr-${Date.now()}`,
      sender: 'user',
      text,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    };

    setMessages(prev => [...prev, userMsg]);
    setInputText('');
    setIsTyping(true);

    setTimeout(() => {
      const replyText = generateAnswer(text);
      const aiMsg: ChatMessage = {
        id: `ai-${Date.now()}`,
        sender: 'ai',
        text: replyText,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      };
      setMessages(prev => [...prev, aiMsg]);
      setIsTyping(false);
    }, 650);
  };

  return (
    <div className="max-w-4xl mx-auto space-y-4 py-2">
      
      {/* Editorial Header matching Wireframe "AI Chatbot" */}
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
              Interactive Telemetry Analyst // Wireframe Flow Step 05
            </div>
            <h2 className="text-xl font-bold tracking-tight text-[#18191c] dark:text-[#edebe6] flex items-center gap-2">
              <span>AI Behavioral Analyst</span>
              <span className="text-[10px] font-mono px-1.5 py-0.2 bg-petrol-50 dark:bg-petrol-900/30 text-petrol-700 dark:text-petrol-400 border border-petrol-200 dark:border-petrol-800 rounded-sm">
                ONLINE
              </span>
            </h2>
          </div>
        </div>

        <button
          onClick={() => setMessages([messages[0]])}
          className="p-1.5 rounded-sm bg-[#ffffff] dark:bg-[#1a1c22] hover:bg-[#edebe4] dark:hover:bg-[#23262f] text-[#636773] dark:text-[#8f94a3] text-xs font-mono flex items-center gap-1.5 border border-[#ded9cc] dark:border-white/[0.1] active:scale-[0.98] transition-all cursor-pointer"
          title="Reset Conversation"
        >
          <RotateCcw className="w-3.5 h-3.5" />
          <span className="hidden sm:inline">Reset</span>
        </button>
      </div>

      {/* Suggested Quick Question Chips */}
      <div className="space-y-1.5">
        <span className="text-[10px] font-mono text-[#737067] dark:text-[#888d9c] uppercase tracking-wider block">
          Suggested Inquiries:
        </span>
        <div className="flex items-center gap-2 overflow-x-auto pb-1">
          {cannedQuestions.map((q, idx) => (
            <button
              key={idx}
              onClick={() => handleSend(q)}
              className="px-2.5 py-1 rounded-sm bg-[#ffffff] dark:bg-[#16171b] hover:bg-[#edebe4] dark:hover:bg-[#20232b] text-[#18191c] dark:text-[#edebe6] text-xs font-mono border border-[#ded9cc] dark:border-white/[0.08] whitespace-nowrap active:scale-[0.98] transition-all cursor-pointer"
            >
              {q}
            </button>
          ))}
        </div>
      </div>

      {/* Console Chat Stream */}
      <div className="cyber-card rounded-md overflow-hidden shadow-panel flex flex-col h-[520px] border">
        
        {/* Messages Stream */}
        <div className="flex-1 p-5 overflow-y-auto space-y-4 font-mono text-xs">
          {messages.map((m) => {
            const isAI = m.sender === 'ai';

            return (
              <div
                key={m.id}
                className={`flex items-start gap-2.5 ${isAI ? 'justify-start' : 'justify-end'}`}
              >
                {isAI && (
                  <div className="w-6 h-6 rounded-sm bg-[#18191c] dark:bg-[#22252e] border border-[#ded9cc] dark:border-white/[0.1] text-petrol-600 dark:text-petrol-400 flex items-center justify-center shrink-0 text-xs">
                    <Bot className="w-3.5 h-3.5" />
                  </div>
                )}

                <div
                  className={`max-w-[85%] rounded-sm p-3.5 leading-relaxed space-y-1 ${
                    isAI
                      ? 'bg-[#edebe4]/50 dark:bg-[#121317] text-[#18191c] dark:text-[#edebe6] border border-[#ded9cc] dark:border-white/[0.08] whitespace-pre-line font-sans text-xs'
                      : 'bg-[#18191c] dark:bg-[#252833] text-white border border-[#2e313c] font-sans text-xs'
                  }`}
                >
                  <p>{m.text}</p>
                  <span className={`text-[10px] font-mono block ${isAI ? 'text-[#7e7b72] dark:text-[#7d8291]' : 'text-slate-400'} text-right pt-1`}>
                    {m.timestamp}
                  </span>
                </div>

                {!isAI && (
                  <div className="w-6 h-6 rounded-sm bg-[#edebe4] dark:bg-[#1e2027] border border-[#ded9cc] dark:border-white/[0.1] text-[#18191c] dark:text-[#edebe6] flex items-center justify-center shrink-0">
                    <User className="w-3.5 h-3.5" />
                  </div>
                )}
              </div>
            );
          })}

          {isTyping && (
            <div className="flex items-center gap-2 text-xs text-[#737067] dark:text-[#888d9c] font-mono">
              <div className="w-6 h-6 rounded-sm bg-[#18191c] dark:bg-[#22252e] text-petrol-400 flex items-center justify-center shrink-0">
                <Bot className="w-3.5 h-3.5" />
              </div>
              <div className="bg-[#edebe4]/50 dark:bg-[#121317] px-3 py-2 rounded-sm border border-[#ded9cc] dark:border-white/[0.08] flex items-center gap-2">
                <span className="w-1.5 h-1.5 bg-petrol-600 dark:bg-petrol-400 animate-pulse" />
                <span className="text-[11px]">Querying telemetry inference models...</span>
              </div>
            </div>
          )}
        </div>

        {/* Input Bar */}
        <div className="p-3 bg-[#edebe4]/40 dark:bg-[#121317] border-t border-[#ded9cc] dark:border-white/[0.08] flex items-center gap-2">
          <input
            type="text"
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleSend()}
            placeholder="Ask about employee's reaction against cyber attack..."
            className="flex-1 bg-[#ffffff] dark:bg-[#18191e] border border-[#ded9cc] dark:border-white/[0.1] rounded-sm px-3.5 py-2 text-xs text-[#18191c] dark:text-[#edebe6] placeholder-[#8a867c] dark:placeholder-[#6e7381] focus:outline-none focus:border-petrol-600"
          />

          <button
            onClick={() => handleSend()}
            disabled={!inputText.trim()}
            className="px-3.5 py-2 rounded-sm bg-petrol-700 dark:bg-petrol-600 hover:bg-petrol-800 dark:hover:bg-petrol-500 disabled:opacity-40 text-white font-semibold text-xs border border-petrol-800 dark:border-petrol-400 active:scale-[0.98] transition-all flex items-center gap-1.5 cursor-pointer"
          >
            <Send className="w-3.5 h-3.5" />
            <span className="hidden sm:inline">Submit</span>
          </button>
        </div>
      </div>
    </div>
  );
};
