import React from 'react';
import { 
  FileText, 
  MessageSquare, 
  PlusCircle, 
  ArrowUpRight,
  ShieldCheck,
  Activity
} from 'lucide-react';
import { WireframePastRequest } from '../types';

interface PastRequestsViewProps {
  requests: WireframePastRequest[];
  onOpenReport: (request: WireframePastRequest) => void;
  onOpenChatbot: (request: WireframePastRequest) => void;
  onNewRequest: () => void;
}

export const PastRequestsView: React.FC<PastRequestsViewProps> = ({
  requests,
  onOpenReport,
  onOpenChatbot,
  onNewRequest,
}) => {
  return (
    <div className="max-w-5xl mx-auto space-y-6 py-2">
      
      {/* Editorial Header matching Wireframe "Past Requests" */}
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 pb-4 border-b border-[#ded9cc] dark:border-white/[0.08]">
        <div>
          <div className="font-mono text-[10px] tracking-wider uppercase text-[#737067] dark:text-[#888d9c]">
            Audit Telemetry // Wireframe Flow Step 03
          </div>
          <h2 className="text-xl sm:text-2xl font-bold tracking-tight text-[#18191c] dark:text-[#edebe6] mt-0.5">
            Past Requests Ledger
          </h2>
          <p className="text-xs text-[#636773] dark:text-[#8f94a3] mt-1">
            Historical simulation campaigns, telemetry records, and forensic audit reports.
          </p>
        </div>

        <button
          onClick={onNewRequest}
          className="flex items-center gap-2 px-3.5 py-2 rounded-sm bg-[#ffffff] dark:bg-[#1a1c22] hover:bg-[#edebe4] dark:hover:bg-[#23262f] text-[#18191c] dark:text-[#edebe6] border border-[#ded9cc] dark:border-white/[0.12] text-xs font-semibold shadow-micro active:scale-[0.98] transition-all duration-200 ease-out cursor-pointer self-start sm:self-auto"
        >
          <PlusCircle className="w-3.5 h-3.5 text-petrol-600 dark:text-petrol-400" />
          <span>New Assessment</span>
        </button>
      </div>

      {/* Requests Ledger Table / Cards matching Wireframe: "dd/mm/yyyy description status" */}
      <div className="space-y-3">
        {requests.map((req) => {
          const isCompleted = req.status === 'Completed';

          return (
            <div
              key={req.id}
              className="cyber-card p-4 sm:p-5 rounded-md flex flex-col md:flex-row md:items-center justify-between gap-4 border hover:border-petrol-600/40 transition-all duration-200"
            >
              {/* Left Column: Date + Description + Telemetry Status */}
              <div className="space-y-1.5 flex-1">
                <div className="flex items-center gap-2">
                  <span className="font-mono text-[11px] font-bold px-2 py-0.5 rounded-sm bg-[#edebe4] dark:bg-[#1f2229] text-[#18191c] dark:text-[#edebe6] border border-[#ded9cc] dark:border-white/[0.08]">
                    {req.date}
                  </span>
                  
                  <span className={`px-2 py-0.5 rounded-sm text-[10px] font-mono uppercase tracking-wider font-semibold border ${
                    isCompleted
                      ? 'bg-sage-50 dark:bg-sage-950/40 text-sage-800 dark:text-sage-300 border-sage-300 dark:border-sage-800'
                      : 'bg-amberwarm-50 dark:bg-amberwarm-950/40 text-amberwarm-800 dark:text-amberwarm-300 border-amberwarm-300 dark:border-amberwarm-800'
                  }`}>
                    {req.status}
                  </span>

                  <span className="text-[11px] font-mono text-[#78756c] dark:text-[#7f8493] hidden sm:inline">
                    // ID: {req.id}
                  </span>
                </div>

                <h3 className="text-sm sm:text-base font-bold text-[#18191c] dark:text-[#edebe6] pt-0.5">
                  {req.description}
                </h3>

                <div className="flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-[#636773] dark:text-[#8f94a3] pt-0.5 font-mono text-[11px]">
                  <span>Scope: <strong className="text-[#18191c] dark:text-[#edebe6]">{req.targetCount} targets</strong></span>
                  <span>•</span>
                  <span>Detection: <strong className="text-petrol-700 dark:text-petrol-400">{req.detectionRate}%</strong></span>
                  <span>•</span>
                  <span>Compromise: <strong className="text-crimson-600 dark:text-crimson-400">{req.compromiseRate}%</strong></span>
                  <span>•</span>
                  <span>Reaction: <strong className="text-[#18191c] dark:text-[#edebe6]">{req.avgResponseTimeSec}s</strong></span>
                </div>
              </div>

              {/* Right Column: The Two Wireframe Branches from User Sketch */}
              <div className="flex items-center gap-2 shrink-0 pt-2 md:pt-0">
                
                {/* Branch 1: Detailed Report */}
                <button
                  onClick={() => onOpenReport(req)}
                  className="flex items-center gap-1.5 px-3 py-1.5 rounded-sm bg-[#ffffff] dark:bg-[#1a1c22] hover:bg-[#edebe4] dark:hover:bg-[#23262f] text-[#18191c] dark:text-[#edebe6] text-xs font-semibold border border-[#ded9cc] dark:border-white/[0.12] active:scale-[0.98] transition-all duration-200 ease-out cursor-pointer shadow-micro"
                >
                  <FileText className="w-3.5 h-3.5 text-petrol-600 dark:text-petrol-400" />
                  <span>Detailed Report</span>
                </button>

                {/* Branch 2: Ask AI Chatbot */}
                <button
                  onClick={() => onOpenChatbot(req)}
                  className="flex items-center gap-1.5 px-3 py-1.5 rounded-sm bg-[#ffffff] dark:bg-[#1a1c22] hover:bg-[#edebe4] dark:hover:bg-[#23262f] text-[#18191c] dark:text-[#edebe6] text-xs font-semibold border border-[#ded9cc] dark:border-white/[0.12] active:scale-[0.98] transition-all duration-200 ease-out cursor-pointer shadow-micro"
                >
                  <MessageSquare className="w-3.5 h-3.5 text-petrol-600 dark:text-petrol-400" />
                  <span>Ask AI Analyst</span>
                </button>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
