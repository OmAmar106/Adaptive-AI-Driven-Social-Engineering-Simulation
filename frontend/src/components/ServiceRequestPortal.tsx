import React, { useState } from 'react';
import { 
  ShieldCheck, 
  PlusCircle, 
  FileText, 
  CheckCircle2, 
  Clock, 
  AlertTriangle, 
  Building2, 
  Mail, 
  Calendar, 
  Users, 
  Lock,
  ChevronDown,
  Check,
  Send
} from 'lucide-react';
import { ServiceRequest, AttackVector } from '../types';

interface ServiceRequestPortalProps {
  requests: ServiceRequest[];
  onCreateRequest: (req: ServiceRequest) => void;
  onApproveRequest: (id: string) => void;
}

export const ServiceRequestPortal: React.FC<ServiceRequestPortalProps> = ({
  requests,
  onCreateRequest,
  onApproveRequest,
}) => {
  const [showNewModal, setShowNewModal] = useState(false);
  const [selectedRequest, setSelectedRequest] = useState<ServiceRequest | null>(requests[0] || null);

  // New request form state
  const [companyName, setCompanyName] = useState('NovaTech Global Enterprises');
  const [requesterName, setRequesterName] = useState('Alexander Vance');
  const [requesterEmail, setRequesterEmail] = useState('a.vance@novatech-corp.com');
  const [contactRole, setContactRole] = useState('Head of Information Security & SOC');
  const [targetDepts, setTargetDepts] = useState<string[]>(['Finance', 'HR', 'Executive']);
  const [totalScope, setTotalScope] = useState(150);
  const [vectors, setVectors] = useState<AttackVector[]>(['Email', 'Voice']);
  const [windowStart, setWindowStart] = useState('2026-11-10');
  const [windowEnd, setWindowEnd] = useState('2026-11-24');
  const [threshold, setThreshold] = useState<'Conservative' | 'Adaptive Balanced' | 'Aggressive Red-Team'>('Adaptive Balanced');
  const [notes, setNotes] = useState('Assess executive whaling and wire-fraud resistance prior to year-end closing.');
  const [legalSigned, setLegalSigned] = useState(false);
  const [formError, setFormError] = useState('');

  const toggleDept = (dept: string) => {
    if (targetDepts.includes(dept)) {
      setTargetDepts(targetDepts.filter(d => d !== dept));
    } else {
      setTargetDepts([...targetDepts, dept]);
    }
  };

  const toggleVector = (vector: AttackVector) => {
    if (vectors.includes(vector)) {
      if (vectors.length > 1) {
        setVectors(vectors.filter(v => v !== vector));
      }
    } else {
      setVectors([...vectors, vector]);
    }
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!legalSigned) {
      setFormError('You must acknowledge the legal assessment authorization and Rules of Engagement.');
      return;
    }
    if (targetDepts.length === 0) {
      setFormError('Please select at least one department within scope.');
      return;
    }

    const newReq: ServiceRequest = {
      id: `SR-2026-${Math.floor(100 + Math.random() * 900)}`,
      companyName,
      requesterName,
      requesterEmail,
      contactRole,
      targetDepartments: targetDepts,
      totalEmployeeScope: totalScope,
      attackVectors: vectors,
      authorizedWindowStart: windowStart,
      authorizedWindowEnd: windowEnd,
      urgencyThreshold: threshold,
      status: 'Pending CISO Approval',
      legalDisclaimerAcknowledged: true,
      notes,
    };

    onCreateRequest(newReq);
    setSelectedRequest(newReq);
    setShowNewModal(false);
    setFormError('');
  };

  return (
    <div className="space-y-6">
      {/* Header Banner */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 p-6 rounded-2xl bg-gradient-to-r from-slate-900 via-cyan-950/30 to-slate-900 border border-slate-800">
        <div>
          <div className="flex items-center gap-2 text-cyan-400 text-xs font-bold uppercase tracking-wider mb-1">
            <ShieldCheck className="w-4 h-4" /> Feature 1: Enterprise Governance
          </div>
          <h2 className="text-xl font-extrabold text-white">Security Assessment Service Request Portal</h2>
          <p className="text-xs text-slate-400 mt-1 max-w-2xl">
            Enterprise clients and CISOs can commission, scope, and authorize controlled adaptive social engineering simulations adhering to NIST 800-53 and ISO 27001 assessment frameworks.
          </p>
        </div>

        <button
          onClick={() => setShowNewModal(true)}
          className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 text-white font-semibold text-xs shadow-lg shadow-cyan-500/20 transition-all shrink-0"
        >
          <PlusCircle className="w-4 h-4" />
          <span>New Assessment Request</span>
        </button>
      </div>

      {/* Grid: Existing Requests & Details Pane */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        
        {/* Left Column: Request List */}
        <div className="lg:col-span-5 space-y-3">
          <div className="flex items-center justify-between px-1">
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-400">
              Active Assessment Engagements ({requests.length})
            </h3>
            <span className="text-[11px] text-slate-500">Authorized ROE Tracking</span>
          </div>

          <div className="space-y-2.5">
            {requests.map((req) => {
              const isSelected = selectedRequest?.id === req.id;
              const isApproved = req.status === 'Authorized & Scheduled' || req.status === 'Active Testing';

              return (
                <div
                  key={req.id}
                  onClick={() => setSelectedRequest(req)}
                  className={`p-4 rounded-xl cursor-pointer transition-all border ${
                    isSelected
                      ? 'bg-slate-800/90 border-cyan-500/50 shadow-md shadow-cyan-500/10'
                      : 'bg-slate-900/60 border-slate-800 hover:border-slate-700'
                  }`}
                >
                  <div className="flex items-start justify-between">
                    <div>
                      <div className="flex items-center gap-2">
                        <span className="font-mono text-xs font-bold text-cyan-400">{req.id}</span>
                        <span className={`px-2 py-0.5 rounded text-[10px] font-semibold ${
                          isApproved 
                            ? 'bg-emerald-950/80 text-emerald-300 border border-emerald-800/60'
                            : 'bg-amber-950/80 text-amber-300 border border-amber-800/60'
                        }`}>
                          {req.status}
                        </span>
                      </div>
                      <h4 className="text-sm font-bold text-white mt-1">{req.companyName}</h4>
                      <p className="text-xs text-slate-400">Requester: {req.requesterName} ({req.contactRole})</p>
                    </div>

                    <div className="text-right">
                      <span className="text-xs font-mono text-slate-300 font-semibold">{req.totalEmployeeScope} targets</span>
                      <div className="text-[10px] text-slate-500 mt-1">{req.authorizedWindowStart}</div>
                    </div>
                  </div>

                  <div className="mt-3 flex items-center gap-2 flex-wrap">
                    {req.attackVectors.map((v) => (
                      <span key={v} className="px-1.5 py-0.5 bg-slate-800 text-slate-300 text-[10px] rounded border border-slate-700">
                        {v}
                      </span>
                    ))}
                    <span className="text-[11px] text-slate-400">
                      • {req.targetDepartments.length} depts in scope
                    </span>
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Right Column: Detailed View & Approval Controls */}
        <div className="lg:col-span-7">
          {selectedRequest ? (
            <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 space-y-6">
              <div className="flex items-start justify-between pb-4 border-b border-slate-800">
                <div>
                  <div className="flex items-center gap-2 text-xs font-mono text-cyan-400 font-bold">
                    <span>{selectedRequest.id}</span>
                    <span>•</span>
                    <span>Engagement Specification</span>
                  </div>
                  <h3 className="text-lg font-bold text-white mt-1">{selectedRequest.companyName}</h3>
                  <p className="text-xs text-slate-400">Authorized by {selectedRequest.requesterName} • {selectedRequest.requesterEmail}</p>
                </div>

                <div className="flex items-center gap-2">
                  {selectedRequest.status === 'Pending CISO Approval' ? (
                    <button
                      onClick={() => onApproveRequest(selectedRequest.id)}
                      className="flex items-center gap-1.5 px-3.5 py-1.5 bg-emerald-600 hover:bg-emerald-500 text-white rounded-lg text-xs font-semibold shadow-md shadow-emerald-600/20 transition-all"
                    >
                      <CheckCircle2 className="w-3.5 h-3.5" />
                      <span>CISO Sign-off & Authorize</span>
                    </button>
                  ) : (
                    <span className="flex items-center gap-1.5 px-3 py-1 bg-emerald-950/60 border border-emerald-800/80 text-emerald-300 rounded-lg text-xs font-medium">
                      <Check className="w-3.5 h-3.5" /> Authorized & Validated
                    </span>
                  )}
                </div>
              </div>

              {/* Scope Breakdown */}
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
                <div className="p-3 bg-slate-950/60 rounded-xl border border-slate-800">
                  <span className="text-slate-500">Employee Scope</span>
                  <div className="text-base font-bold text-white font-mono mt-0.5">
                    {selectedRequest.totalEmployeeScope} Users
                  </div>
                </div>
                <div className="p-3 bg-slate-950/60 rounded-xl border border-slate-800">
                  <span className="text-slate-500">Attack Vectors</span>
                  <div className="text-sm font-bold text-cyan-400 mt-0.5">
                    {selectedRequest.attackVectors.join(', ')}
                  </div>
                </div>
                <div className="p-3 bg-slate-950/60 rounded-xl border border-slate-800">
                  <span className="text-slate-500">Urgency Model</span>
                  <div className="text-sm font-bold text-amber-400 mt-0.5">
                    {selectedRequest.urgencyThreshold}
                  </div>
                </div>
                <div className="p-3 bg-slate-950/60 rounded-xl border border-slate-800">
                  <span className="text-slate-500">ROE Window</span>
                  <div className="text-xs font-semibold text-slate-300 mt-0.5">
                    {selectedRequest.authorizedWindowStart} to {selectedRequest.authorizedWindowEnd}
                  </div>
                </div>
              </div>

              {/* In-Scope Departments */}
              <div>
                <h4 className="text-xs font-bold uppercase tracking-wider text-slate-400 mb-2">
                  Targeted Business Units
                </h4>
                <div className="flex flex-wrap gap-2">
                  {selectedRequest.targetDepartments.map((dept) => (
                    <span key={dept} className="px-3 py-1 rounded-lg bg-cyan-950/40 text-cyan-300 border border-cyan-800/50 text-xs font-medium">
                      🏢 {dept}
                    </span>
                  ))}
                </div>
              </div>

              {/* Assessment Objectives & Engagement Notes */}
              <div>
                <h4 className="text-xs font-bold uppercase tracking-wider text-slate-400 mb-1.5">
                  Assessment Directives & Rules of Engagement (ROE)
                </h4>
                <div className="p-3.5 bg-slate-950/50 rounded-xl border border-slate-800 text-xs text-slate-300 leading-relaxed font-mono">
                  {selectedRequest.notes}
                </div>
              </div>

              {/* Legal Authorization Box */}
              <div className="p-4 rounded-xl bg-slate-950/80 border border-slate-800 flex items-start gap-3">
                <Lock className="w-4 h-4 text-emerald-400 shrink-0 mt-0.5" />
                <div className="text-xs">
                  <div className="font-semibold text-slate-200">Legal Authorization & Safe-Harbor Attestation</div>
                  <p className="text-slate-400 mt-0.5">
                    The requested social engineering simulation is strictly for vulnerability defense evaluation. No sensitive customer credentials or corporate funds will be harvested. All payloads are telemetry-only.
                  </p>
                </div>
              </div>
            </div>
          ) : (
            <div className="h-64 flex items-center justify-center text-slate-500 text-xs bg-slate-900/40 rounded-2xl border border-slate-800">
              Select an assessment request on the left to view authorization details.
            </div>
          )}
        </div>
      </div>

      {/* Modal: New Service Request Form */}
      {showNewModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-sm">
          <div className="relative w-full max-w-2xl bg-[#0c1220] border border-cyan-500/30 rounded-2xl p-6 max-h-[90vh] overflow-y-auto shadow-2xl">
            <div className="flex items-center justify-between pb-3 border-b border-slate-800">
              <div className="flex items-center gap-2">
                <ShieldCheck className="w-5 h-5 text-cyan-400" />
                <h3 className="text-base font-bold text-white">Create Security Assessment Commission</h3>
              </div>
              <button
                onClick={() => setShowNewModal(false)}
                className="text-slate-400 hover:text-white text-sm"
              >
                ✕
              </button>
            </div>

            <form onSubmit={handleSubmit} className="mt-4 space-y-4 text-xs">
              {formError && (
                <div className="p-3 rounded-lg bg-rose-950/60 border border-rose-800 text-rose-300 flex items-center gap-2">
                  <AlertTriangle className="w-4 h-4 shrink-0" />
                  <span>{formError}</span>
                </div>
              )}

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div>
                  <label className="block text-slate-300 font-semibold mb-1">Company / Organization Name</label>
                  <input
                    type="text"
                    value={companyName}
                    onChange={(e) => setCompanyName(e.target.value)}
                    required
                    className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white focus:outline-none focus:border-cyan-500"
                  />
                </div>

                <div>
                  <label className="block text-slate-300 font-semibold mb-1">Requester Full Name</label>
                  <input
                    type="text"
                    value={requesterName}
                    onChange={(e) => setRequesterName(e.target.value)}
                    required
                    className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white focus:outline-none focus:border-cyan-500"
                  />
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div>
                  <label className="block text-slate-300 font-semibold mb-1">CISO / Requester Email</label>
                  <input
                    type="email"
                    value={requesterEmail}
                    onChange={(e) => setRequesterEmail(e.target.value)}
                    required
                    className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white focus:outline-none focus:border-cyan-500"
                  />
                </div>

                <div>
                  <label className="block text-slate-300 font-semibold mb-1">Requester Security Role</label>
                  <input
                    type="text"
                    value={contactRole}
                    onChange={(e) => setContactRole(e.target.value)}
                    required
                    className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white focus:outline-none focus:border-cyan-500"
                  />
                </div>
              </div>

              {/* Department Checklist */}
              <div>
                <label className="block text-slate-300 font-semibold mb-1.5">
                  Target Departments in Scope
                </label>
                <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
                  {['Finance', 'HR', 'Engineering', 'Executive', 'Sales & Marketing', 'Legal & Compliance', 'Customer Support'].map((d) => {
                    const isChecked = targetDepts.includes(d);
                    return (
                      <button
                        type="button"
                        key={d}
                        onClick={() => toggleDept(d)}
                        className={`px-3 py-2 rounded-lg border text-left transition-all ${
                          isChecked
                            ? 'bg-cyan-950/70 border-cyan-500 text-cyan-300'
                            : 'bg-slate-900/60 border-slate-800 text-slate-400 hover:border-slate-700'
                        }`}
                      >
                        <div className="flex items-center justify-between">
                          <span>{d}</span>
                          {isChecked && <Check className="w-3.5 h-3.5 text-cyan-400" />}
                        </div>
                      </button>
                    );
                  })}
                </div>
              </div>

              {/* Vectors & Employee Count */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div>
                  <label className="block text-slate-300 font-semibold mb-1.5">Authorized Attack Vectors</label>
                  <div className="flex gap-2">
                    {(['Email', 'Voice', 'SMS'] as AttackVector[]).map((v) => {
                      const isChecked = vectors.includes(v);
                      return (
                        <button
                          type="button"
                          key={v}
                          onClick={() => toggleVector(v)}
                          className={`flex-1 py-1.5 rounded-lg border font-semibold text-center transition-all ${
                            isChecked
                              ? 'bg-cyan-600 text-white border-cyan-500'
                              : 'bg-slate-900 border-slate-700 text-slate-400'
                          }`}
                        >
                          {v}
                        </button>
                      );
                    })}
                  </div>
                </div>

                <div>
                  <label className="block text-slate-300 font-semibold mb-1">Total Target Employees</label>
                  <input
                    type="number"
                    min="5"
                    max="10000"
                    value={totalScope}
                    onChange={(e) => setTotalScope(Number(e.target.value))}
                    className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white focus:outline-none focus:border-cyan-500"
                  />
                </div>
              </div>

              {/* Assessment Window Dates */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div>
                  <label className="block text-slate-300 font-semibold mb-1">Start Date</label>
                  <input
                    type="date"
                    value={windowStart}
                    onChange={(e) => setWindowStart(e.target.value)}
                    className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white focus:outline-none focus:border-cyan-500"
                  />
                </div>

                <div>
                  <label className="block text-slate-300 font-semibold mb-1">End Date</label>
                  <input
                    type="date"
                    value={windowEnd}
                    onChange={(e) => setWindowEnd(e.target.value)}
                    className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white focus:outline-none focus:border-cyan-500"
                  />
                </div>
              </div>

              {/* Urgency Threshold */}
              <div>
                <label className="block text-slate-300 font-semibold mb-1">AI Attacker Urgency Threshold</label>
                <div className="grid grid-cols-3 gap-2">
                  {(['Conservative', 'Adaptive Balanced', 'Aggressive Red-Team'] as const).map((t) => (
                    <button
                      type="button"
                      key={t}
                      onClick={() => setThreshold(t)}
                      className={`py-2 px-2 rounded-lg border text-center transition-all ${
                        threshold === t
                          ? 'bg-blue-600 text-white border-blue-400 font-semibold'
                          : 'bg-slate-900 border-slate-700 text-slate-400'
                      }`}
                    >
                      {t}
                    </button>
                  ))}
                </div>
              </div>

              {/* Notes */}
              <div>
                <label className="block text-slate-300 font-semibold mb-1">Special Assessment Instructions & ROE</label>
                <textarea
                  rows={2}
                  value={notes}
                  onChange={(e) => setNotes(e.target.value)}
                  className="w-full bg-slate-900 border border-slate-700 rounded-lg p-2.5 text-white focus:outline-none focus:border-cyan-500"
                />
              </div>

              {/* Legal Acknowledgment */}
              <div className="p-3 bg-slate-950 rounded-xl border border-slate-800 flex items-start gap-2.5">
                <input
                  type="checkbox"
                  id="legal"
                  checked={legalSigned}
                  onChange={(e) => setLegalSigned(e.target.checked)}
                  className="mt-0.5 rounded border-slate-700 text-cyan-600 focus:ring-0"
                />
                <label htmlFor="legal" className="text-[11px] text-slate-300 cursor-pointer">
                  I represent that I have corporate authority to authorize penetration testing simulations against the designated email addresses and phone extensions under corporate jurisdiction.
                </label>
              </div>

              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setShowNewModal(false)}
                  className="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-lg font-semibold"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="flex items-center gap-1.5 px-4 py-2 bg-cyan-600 hover:bg-cyan-500 text-white rounded-lg font-semibold shadow-md shadow-cyan-600/30"
                >
                  <Send className="w-3.5 h-3.5" />
                  <span>Submit Request for CISO Authorization</span>
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
