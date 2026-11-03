import React, { useState } from 'react';
import { 
  Radio, 
  Activity, 
  Clock, 
  AlertCircle, 
  CheckCircle2, 
  ExternalLink, 
  ShieldAlert, 
  Filter, 
  Search,
  Eye,
  KeyRound,
  Send,
  Flag,
  TrendingDown
} from 'lucide-react';
import { SimulationEvent, SimulationCampaign } from '../types';

interface EmailTrackingTelemetryProps {
  events: SimulationEvent[];
  campaigns: SimulationCampaign[];
  onSelectEmployeeById: (id: string) => void;
}

export const EmailTrackingTelemetry: React.FC<EmailTrackingTelemetryProps> = ({
  events,
  campaigns,
  onSelectEmployeeById,
}) => {
  const [filterAction, setFilterAction] = useState<string>('All');
  const [searchTerm, setSearchTerm] = useState('');

  const filteredEvents = events.filter((evt) => {
    const matchesAction = filterAction === 'All' || evt.action === filterAction;
    const matchesSearch = 
      evt.employeeName.toLowerCase().includes(searchTerm.toLowerCase()) ||
      evt.employeeEmail.toLowerCase().includes(searchTerm.toLowerCase()) ||
      evt.department.toLowerCase().includes(searchTerm.toLowerCase());
    return matchesAction && matchesSearch;
  });

  // Calculate funnel metrics
  const totalSent = 48;
  const delivered = 47;
  const opened = 38;
  const clicked = 14;
  const credentialsSubmitted = 7;
  const reported = 21;

  const getActionBadge = (action: SimulationEvent['action']) => {
    switch (action) {
      case 'Credentials Submitted':
        return 'bg-rose-950 text-rose-300 border-rose-800 font-bold';
      case 'Link Clicked':
        return 'bg-amber-950 text-amber-300 border-amber-800';
      case 'Opened':
        return 'bg-blue-950 text-blue-300 border-blue-800';
      case 'Reported':
        return 'bg-emerald-950 text-emerald-300 border-emerald-800 font-bold';
      case 'Delivered':
      case 'Sent':
      default:
        return 'bg-slate-800 text-slate-300 border-slate-700';
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 p-6 rounded-2xl bg-gradient-to-r from-slate-900 via-sky-950/20 to-slate-900 border border-slate-800">
        <div>
          <div className="flex items-center gap-2 text-sky-400 text-xs font-bold uppercase tracking-wider mb-1">
            <Radio className="w-4 h-4 animate-pulse" /> Feature 6: Real-Time Attack Telemetry
          </div>
          <h2 className="text-xl font-extrabold text-white">Email Tracking & Simulation Telemetry</h2>
          <p className="text-xs text-slate-400 mt-1 max-w-2xl">
            Live telemetry stream recording pixel opens, anchor redirects, credential field keystrokes, and security alert button triggers with millisecond-precision timestamps.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <div className="flex items-center gap-2 px-3 py-1.5 bg-slate-900/90 rounded-xl border border-slate-800 text-xs text-slate-300">
            <span className="w-2.5 h-2.5 rounded-full bg-emerald-500 animate-ping" />
            <span>Telemetry Receiver: <strong>LISTENING</strong></span>
          </div>
        </div>
      </div>

      {/* High-Level Conversion Funnel & Speed Cards */}
      <div className="grid grid-cols-2 md:grid-cols-6 gap-3">
        <div className="p-4 bg-slate-900/70 border border-slate-800 rounded-xl">
          <span className="text-[10px] text-slate-500 uppercase font-bold tracking-wider">Total Dispatched</span>
          <div className="text-lg font-bold text-white font-mono mt-1">{totalSent}</div>
          <span className="text-[10px] text-slate-400">100% Initiated</span>
        </div>

        <div className="p-4 bg-slate-900/70 border border-slate-800 rounded-xl">
          <span className="text-[10px] text-slate-500 uppercase font-bold tracking-wider">Delivered</span>
          <div className="text-lg font-bold text-cyan-400 font-mono mt-1">{delivered}</div>
          <span className="text-[10px] text-slate-400">97.9% Reach</span>
        </div>

        <div className="p-4 bg-slate-900/70 border border-slate-800 rounded-xl">
          <span className="text-[10px] text-slate-500 uppercase font-bold tracking-wider">Opened</span>
          <div className="text-lg font-bold text-blue-400 font-mono mt-1">{opened}</div>
          <span className="text-[10px] text-slate-400">79.1% Open Rate</span>
        </div>

        <div className="p-4 bg-slate-900/70 border border-slate-800 rounded-xl">
          <span className="text-[10px] text-slate-500 uppercase font-bold tracking-wider">Links Clicked</span>
          <div className="text-lg font-bold text-amber-400 font-mono mt-1">{clicked}</div>
          <span className="text-[10px] text-amber-300/80">29.1% Click Rate</span>
        </div>

        <div className="p-4 bg-slate-900/70 border border-slate-800 rounded-xl">
          <span className="text-[10px] text-slate-500 uppercase font-bold tracking-wider">Credentials Phished</span>
          <div className="text-lg font-bold text-rose-500 font-mono mt-1">{credentialsSubmitted}</div>
          <span className="text-[10px] text-rose-400">14.5% Compromise</span>
        </div>

        <div className="p-4 bg-slate-900/70 border border-slate-800 rounded-xl">
          <span className="text-[10px] text-slate-500 uppercase font-bold tracking-wider">Reported (PhishAlert)</span>
          <div className="text-lg font-bold text-emerald-400 font-mono mt-1">{reported}</div>
          <span className="text-[10px] text-emerald-300">43.7% Resilient</span>
        </div>
      </div>

      {/* Live Event Stream Table & Filters */}
      <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-5 space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 pb-3 border-b border-slate-800">
          <div className="flex items-center gap-2">
            <Activity className="w-4 h-4 text-cyan-400" />
            <h3 className="text-xs font-bold uppercase tracking-wider text-white">
              Real-Time Behavioral Interaction Stream
            </h3>
          </div>

          <div className="flex items-center gap-2 flex-wrap">
            <div className="relative">
              <Search className="w-3.5 h-3.5 absolute left-2.5 top-2 text-slate-500" />
              <input
                type="text"
                placeholder="Filter events..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="bg-slate-950 border border-slate-800 rounded-lg pl-8 pr-2.5 py-1 text-white text-xs placeholder-slate-500 focus:outline-none focus:border-cyan-500"
              />
            </div>

            <select
              value={filterAction}
              onChange={(e) => setFilterAction(e.target.value)}
              className="bg-slate-950 border border-slate-800 rounded-lg px-2.5 py-1 text-slate-300 text-xs focus:outline-none focus:border-cyan-500"
            >
              <option value="All">All Actions</option>
              <option value="Credentials Submitted">Credentials Submitted</option>
              <option value="Link Clicked">Link Clicked</option>
              <option value="Opened">Opened</option>
              <option value="Reported">Reported</option>
            </select>
          </div>
        </div>

        {/* Stream Table */}
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-950/70 border-b border-slate-800 text-slate-400 uppercase tracking-wider font-semibold">
              <tr>
                <th className="py-2.5 px-3">Timestamp</th>
                <th className="py-2.5 px-3">Employee</th>
                <th className="py-2.5 px-3">Department</th>
                <th className="py-2.5 px-3">Persuasion Tactic</th>
                <th className="py-2.5 px-3">Urgency</th>
                <th className="py-2.5 px-3">Observed Action</th>
                <th className="py-2.5 px-3 text-right">Time to React</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 font-mono">
              {filteredEvents.map((evt) => (
                <tr key={evt.id} className="hover:bg-slate-800/40 transition-colors">
                  <td className="py-2.5 px-3 text-slate-400 text-[11px] whitespace-nowrap">
                    {evt.timestamp}
                  </td>

                  <td className="py-2.5 px-3">
                    <button
                      onClick={() => onSelectEmployeeById(evt.employeeId)}
                      className="text-left font-sans font-semibold text-white hover:text-cyan-400 transition-colors"
                    >
                      {evt.employeeName}
                    </button>
                    <div className="text-[10px] text-slate-500">{evt.employeeEmail}</div>
                  </td>

                  <td className="py-2.5 px-3 font-sans text-slate-300">
                    {evt.department}
                  </td>

                  <td className="py-2.5 px-3 font-sans">
                    <span className="text-cyan-300 font-semibold">{evt.tactic}</span>
                    <span className="text-slate-500 text-[10px] block">Stage {evt.stage}</span>
                  </td>

                  <td className="py-2.5 px-3 font-sans">
                    <span className={`px-2 py-0.5 rounded text-[10px] font-semibold ${
                      evt.urgencyLevel === 'Critical' ? 'text-rose-400 bg-rose-950/60' :
                      evt.urgencyLevel === 'Urgent' ? 'text-amber-400 bg-amber-950/60' :
                      'text-slate-300 bg-slate-800'
                    }`}>
                      {evt.urgencyLevel}
                    </span>
                  </td>

                  <td className="py-2.5 px-3">
                    <span className={`px-2 py-0.5 rounded text-[10px] border ${getActionBadge(evt.action)}`}>
                      {evt.action}
                    </span>
                  </td>

                  <td className="py-2.5 px-3 text-right">
                    {evt.timeToReactSec ? (
                      <span className={`font-bold ${evt.timeToReactSec < 60 ? 'text-rose-400' : 'text-slate-300'}`}>
                        {evt.timeToReactSec}s
                      </span>
                    ) : (
                      <span className="text-slate-600">—</span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
