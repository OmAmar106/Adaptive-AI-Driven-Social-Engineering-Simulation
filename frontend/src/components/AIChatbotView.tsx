import React, { useState } from 'react';
import { 
  MessageSquare, 
  Send, 
  Bot, 
  User, 
  ArrowLeft, 
  Sparkles, 
  RotateCcw,
  ShieldAlert,
  HelpCircle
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
      text: `Hello! I am your AI Behavioral Analysis Assistant. You can ask me anything about your employees' reactions against our simulated cyber attacks, vishing transcripts, or vulnerability trends.`,
      timestamp: 'Just now'
    }
  ]);
  const [inputText, setInputText] = useState('');
  const [isTyping, setIsTyping] = useState(false);

  const cannedQuestions = [
    "Why did Sarah Jenkins submit credentials in the wire fraud attack?",
    "Did Aisha Al-Mansoor verify the IT caller's credentials?",
    "Which department had the highest urgency vulnerability?",
    "Summarize the audio transcripts and employee hesitation markers"
  ];

  const generateAnswer = (query: string): string => {
    const q = query.toLowerCase();
    if (q.includes('sarah') || q.includes('wire') || q.includes('frankfurt')) {
      return `Sarah Jenkins (Senior Accounts Payable) succumbed to the attack because of two correlated cognitive levers:
1. Executive Authority Deference (72%): The sender impersonated CFO Julian Henderson and invoked a confidential board acquisition.
2. Artificial Urgency (88%): The attacker placed a strict 4:00 PM CET deadline to prevent her from taking a 30-second breath.
Sarah clicked the escrow disbursement link and submitted credentials in 42 seconds without cross-verifying over Slack or telephone. Recommended Module: "Spotting Executive Impersonation & Whaling Traps".`;
    }

    if (q.includes('aisha') || q.includes('entra') || q.includes('caller')) {
      return `Aisha Al-Mansoor (Senior Privacy Counsel) exhibited exemplary security defense:
• In the Vishing Call: When the AI caller claimed to be Robert Croft from IT Security and demanded her Active Directory PIN, Aisha immediately challenged the caller for a valid ServiceNow incident number. When the caller escalated pressure, she terminated the call in 44 seconds and dialed the verified IT internal extension.
• In the Email Simulation: She recognized the spoofed domain and reported it via the PhishAlert button in 38 seconds. Resilience score: 92/100.`;
    }

    if (q.includes('department') || q.includes('urgency') || q.includes('finance')) {
      return `Based on telemetry across all departments:
1. Finance & Billing had the highest susceptibility (71.4% compromise rate) primarily driven by wire cutoff anxiety and fast-paced payment queues.
2. Human Resources was second (66.7%), vulnerable to authority intimidation and employee dispute notices.
3. DevOps & Engineering showed strong resilience against generic scams (25% compromise), but fell for spoofed GitHub PAT tokens and AWS IAM rotation pretexts.`;
    }

    return `Analysis based on ${request ? request.description : 'latest simulation telemetry'}:
• Detection Rate: ${request ? request.detectionRate : 74}% of targeted employees recognized and reported the attack vectors.
• Call Hesitation: The AI voice bot detected an average hesitation marker of 420ms before employees either challenged the caller or complied with the 2FA token request.
• Recommendation: Implement mandatory dual-channel verbal verification for all payment release authorizations above ₹1,00,000.`;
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
    }, 700);
  };

  return (
    <div className="max-w-4xl mx-auto space-y-5 py-4">
      
      {/* Header matching Image 2 "AI Chatbot" */}
      <div className="flex items-center justify-between pb-2 border-b border-slate-200 dark:border-slate-800">
        <div className="flex items-center gap-3">
          <button
            onClick={onBack}
            className="p-2 rounded-xl bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-300 transition-colors"
          >
            <ArrowLeft className="w-4 h-4" />
          </button>
          <div>
            <div className="flex items-center gap-2">
              <Bot className="w-5 h-5 text-indigo-600 dark:text-indigo-400" />
              <h2 className="text-xl sm:text-2xl font-black text-slate-900 dark:text-white">
                AI Chatbot
              </h2>
            </div>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
              Ask about employee's reaction against cyber attack (Image 2 Wireframe Flow)
            </p>
          </div>
        </div>

        <button
          onClick={() => setMessages([messages[0]])}
          className="p-2 rounded-xl bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 text-slate-600 dark:text-slate-300 text-xs font-semibold flex items-center gap-1.5"
          title="Reset Conversation"
        >
          <RotateCcw className="w-3.5 h-3.5" />
          <span className="hidden sm:inline">Reset</span>
        </button>
      </div>

      {/* Suggested Quick Question Chips */}
      <div className="space-y-1.5">
        <span className="text-[11px] font-bold text-slate-500 uppercase tracking-wider block">
          Suggested Inquiries:
        </span>
        <div className="flex items-center gap-2 overflow-x-auto pb-1">
          {cannedQuestions.map((q, idx) => (
            <button
              key={idx}
              onClick={() => handleSend(q)}
              className="px-3 py-1.5 rounded-xl bg-slate-100 dark:bg-slate-900 hover:bg-indigo-50 dark:hover:bg-indigo-950/60 text-slate-700 dark:text-slate-300 hover:text-indigo-600 dark:hover:text-indigo-300 text-xs font-medium border border-slate-200 dark:border-slate-800 whitespace-nowrap transition-colors"
            >
              💬 {q}
            </button>
          ))}
        </div>
      </div>

      {/* Chat Window Container */}
      <div className="cyber-card rounded-3xl overflow-hidden shadow-2xl flex flex-col h-[520px] border">
        
        {/* Messages Stream */}
        <div className="flex-1 p-5 overflow-y-auto space-y-4">
          {messages.map((m) => {
            const isAI = m.sender === 'ai';

            return (
              <div
                key={m.id}
                className={`flex items-start gap-3 ${isAI ? 'justify-start' : 'justify-end'}`}
              >
                {isAI && (
                  <div className="w-8 h-8 rounded-full bg-indigo-600 text-white flex items-center justify-center shrink-0 shadow-sm">
                    <Bot className="w-4 h-4" />
                  </div>
                )}

                <div
                  className={`max-w-[80%] rounded-2xl p-4 text-xs leading-relaxed space-y-1 shadow-sm ${
                    isAI
                      ? 'bg-slate-100 dark:bg-slate-950 text-slate-800 dark:text-slate-200 border border-slate-200 dark:border-slate-800 whitespace-pre-line'
                      : 'bg-indigo-600 text-white'
                  }`}
                >
                  <p>{m.text}</p>
                  <span className={`text-[10px] block ${isAI ? 'text-slate-400' : 'text-indigo-200'} text-right`}>
                    {m.timestamp}
                  </span>
                </div>

                {!isAI && (
                  <div className="w-8 h-8 rounded-full bg-slate-700 text-white flex items-center justify-center shrink-0 shadow-sm">
                    <User className="w-4 h-4" />
                  </div>
                )}
              </div>
            );
          })}

          {isTyping && (
            <div className="flex items-center gap-3 text-xs text-slate-500">
              <div className="w-8 h-8 rounded-full bg-indigo-600 text-white flex items-center justify-center shrink-0">
                <Bot className="w-4 h-4" />
              </div>
              <div className="bg-slate-100 dark:bg-slate-950 p-3 rounded-2xl border border-slate-200 dark:border-slate-800 flex items-center gap-1.5">
                <span className="w-1.5 h-1.5 rounded-full bg-indigo-500 animate-bounce" />
                <span className="w-1.5 h-1.5 rounded-full bg-indigo-500 animate-bounce [animation-delay:0.2s]" />
                <span className="w-1.5 h-1.5 rounded-full bg-indigo-500 animate-bounce [animation-delay:0.4s]" />
                <span className="text-[11px] text-slate-400 font-mono ml-1">Analyzing simulation response logs...</span>
              </div>
            </div>
          )}
        </div>

        {/* Input Bar */}
        <div className="p-3 bg-slate-50 dark:bg-slate-950 border-t border-slate-200 dark:border-slate-800 flex items-center gap-2">
          <input
            type="text"
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleSend()}
            placeholder="Ask about employee's reaction against cyber attack..."
            className="flex-1 bg-white dark:bg-slate-900 border border-slate-300 dark:border-slate-700 rounded-xl px-4 py-2.5 text-xs text-slate-900 dark:text-white placeholder-slate-400 focus:outline-none focus:border-indigo-500"
          />

          <button
            onClick={() => handleSend()}
            disabled={!inputText.trim()}
            className="px-4 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 disabled:opacity-40 text-white font-bold text-xs shadow-md shadow-indigo-600/30 transition-all flex items-center gap-1.5 cursor-pointer"
          >
            <Send className="w-3.5 h-3.5" />
            <span className="hidden sm:inline">Send</span>
          </button>
        </div>
      </div>
    </div>
  );
};
