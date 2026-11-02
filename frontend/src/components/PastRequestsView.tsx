import React from 'react';
import { 
  FileText, 
  MessageSquare, 
  ChevronRight, 
  Clock, 
  Calendar, 
  CheckCircle2, 
  ArrowRight,
  PlusCircle,
  Eye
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
    <div className="max-w-5xl mx-auto space-y-6 py-4">
      
      {/* Header matching Image 2 "Past Requests" */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 pb-2 border-b border-slate-200 dark:border-slate-800">
        <div>
          <h2 className="text-2xl font-black text-slate-900 dark:text-white tracking-tight">
            Past Requests
          </h2>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
            Historical security simulation commissions, telemetry records, and reports.
          </p>
        </div>

        <button
          onClick={onNewRequest}
          className="flex items-center gap-2 px-4 py-2 rounded-xl bg-cyan-600 hover:bg-cyan-500 text-white font-bold text-xs shadow-md shadow-cyan-600/20 transition-all self-start sm:self-auto"
        >
          <PlusCircle className="w-4 h-4" />
          <span>New Assessment</span>
        </button>
      </div>

      {/* Requests List matching Image 2: "dd/mm/yyyy description status" */}
      <div className="space-y-3">
        {requests.map((req) => {
          const isCompleted = req.status === 'Completed';

          return (
            <div
              key={req.id}
              className="cyber-card p-5 sm:p-6 rounded-3xl flex flex-col md:flex-row md:items-center justify-between gap-4 transition-all duration-200 hover:border-cyan-500/50"
            >
              {/* Left Column: Date + Description + Status */}
              <div className="space-y-1.5 flex-1">
                <div className="flex items-center gap-2.5">
                  <span className="font-mono text-xs font-bold px-2.5 py-0.5 rounded-lg bg-slate-100 dark:bg-slate-800 text-cyan-700 dark:text-cyan-300 border border-slate-200 dark:border-slate-700">
                    📅 {req.date}
                  </span>
                  
                  <span className={`px-2.5 py-0.5 rounded-full text-[10px] font-bold border uppercase tracking-wider ${
                    isCompleted
                      ? 'bg-emerald-50 dark:bg-emerald-950/80 text-emerald-700 dark:text-emerald-300 border-emerald-300 dark:border-emerald-800'
                      : 'bg-amber-50 dark:bg-amber-950/80 text-amber-700 dark:text-amber-300 border-amber-300 dark:border-amber-800'
                  }`}>
                    {req.status}
                  </span>
                </div>

                <h3 className="text-base font-bold text-slate-900 dark:text-white pt-0.5">
                  {req.description}
                </h3>

                <div className="flex items-center gap-4 text-xs text-slate-500 dark:text-slate-400 pt-1">
                  <span>Scope: <strong>{req.targetCount} targets</strong></span>
                  <span>•</span>
                  <span>Detection: <strong className="text-cyan-600 dark:text-cyan-400 font-mono">{req.detectionRate}%</strong></span>
                  <span>•</span>
                  <span>Compromise: <strong className="text-rose-600 dark:text-rose-400 font-mono">{req.compromiseRate}%</strong></span>
                </div>
              </div>

              {/* Right Column: The Two Wireframe Branches from Image 2 */}
              <div className="flex items-center gap-2.5 shrink-0 pt-2 md:pt-0">
                
                {/* Branch 1: Detailed Report */}
                <button
                  onClick={() => onOpenReport(req)}
                  className="flex items-center gap-1.5 px-4 py-2.5 rounded-xl bg-slate-100 dark:bg-slate-800 hover:bg-cyan-50 dark:hover:bg-slate-700 hover:text-cyan-700 dark:hover:text-cyan-300 text-slate-700 dark:text-slate-200 text-xs font-bold border border-slate-200 dark:border-slate-700 transition-colors shadow-sm"
                >
                  <FileText className="w-4 h-4 text-cyan-600 dark:text-cyan-400" />
                  <span>Detailed Report</span>
                </button>

                {/* Branch 2: AI Chatbot */}
                <button
                  onClick={() => onOpenChatbot(req)}
                  className="flex items-center gap-1.5 px-4 py-2.5 rounded-xl bg-indigo-50 dark:bg-indigo-950/60 hover:bg-indigo-100 dark:hover:bg-indigo-900/60 text-indigo-700 dark:text-indigo-300 text-xs font-bold border border-indigo-200 dark:border-indigo-800 transition-colors shadow-sm"
                >
                  <MessageSquare className="w-4 h-4 text-indigo-600 dark:text-indigo-400" />
                  <span>Ask AI Chatbot</span>
                </button>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
