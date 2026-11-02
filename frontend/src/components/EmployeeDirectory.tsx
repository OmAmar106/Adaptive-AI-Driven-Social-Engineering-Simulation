import React, { useState } from 'react';
import { 
  Users, 
  Search, 
  Filter, 
  UserPlus, 
  Upload, 
  Download, 
  Mail, 
  Phone, 
  ShieldAlert, 
  ShieldCheck, 
  ChevronRight, 
  Tag, 
  Briefcase,
  AlertOctagon,
  Eye,
  Crosshair
} from 'lucide-react';
import { Employee, RiskTier } from '../types';

interface EmployeeDirectoryProps {
  employees: Employee[];
  onAddEmployee: (employee: Employee) => void;
  onSelectEmployee: (employee: Employee) => void;
  onLaunchTargetedAttack: (employee: Employee) => void;
}

export const EmployeeDirectory: React.FC<EmployeeDirectoryProps> = ({
  employees,
  onAddEmployee,
  onSelectEmployee,
  onLaunchTargetedAttack,
}) => {
  const [searchTerm, setSearchTerm] = useState('');
  const [deptFilter, setDeptFilter] = useState('All');
  const [tierFilter, setTierFilter] = useState('All');
  const [showAddModal, setShowAddModal] = useState(false);
  const [showImportToast, setShowImportToast] = useState(false);

  // New Employee Form State
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [phone, setPhone] = useState('');
  const [department, setDepartment] = useState<Employee['department']>('Finance');
  const [role, setRole] = useState('');
  const [tags, setTags] = useState('Handles Wire Transfers, High Value');

  const filteredEmployees = employees.filter((emp) => {
    const matchesSearch = 
      emp.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      emp.email.toLowerCase().includes(searchTerm.toLowerCase()) ||
      emp.role.toLowerCase().includes(searchTerm.toLowerCase());
    
    const matchesDept = deptFilter === 'All' || emp.department === deptFilter;
    const matchesTier = tierFilter === 'All' || emp.riskTier === tierFilter;

    return matchesSearch && matchesDept && matchesTier;
  });

  const handleAddSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!name || !email) return;

    const newEmp: Employee = {
      id: `emp-${Math.floor(200 + Math.random() * 800)}`,
      name,
      email,
      phone: phone || '+1 (555) 000-0000',
      department,
      role: role || 'Enterprise Staff',
      avatar: `https://images.unsplash.com/photo-1535713875002-d1d0cf377fde?w=150`,
      riskScore: 50,
      riskTier: 'Medium',
      clusterId: 'cluster-2',
      clusterName: 'Urgency-Susceptible (Finance & Billing)',
      vulnerabilities: {
        urgencyBias: 55,
        authorityDeference: 50,
        lackOfVerification: 60,
        peerProof: 40,
        greedCuriosity: 30,
        fearIntimidation: 45
      },
      stats: {
        simulationsReceived: 0,
        detectedCount: 0,
        unsafeActionsCount: 0,
        avgTimeToReportSec: 0,
        lastTrainedAt: 'Not trained yet',
        trainingCompletedCount: 0,
        compromiseRate: 0
      },
      tags: tags.split(',').map(t => t.trim()).filter(Boolean)
    };

    onAddEmployee(newEmp);
    setShowAddModal(false);
    setName('');
    setEmail('');
    setPhone('');
    setRole('');
  };

  const handleSimulateCSVImport = () => {
    setShowImportToast(true);
    setTimeout(() => setShowImportToast(false), 3500);
  };

  const getTierBadge = (tier: RiskTier) => {
    switch (tier) {
      case 'Critical':
        return 'bg-rose-950/80 text-rose-300 border-rose-800/80';
      case 'High':
        return 'bg-amber-950/80 text-amber-300 border-amber-800/80';
      case 'Medium':
        return 'bg-blue-950/80 text-blue-300 border-blue-800/80';
      case 'Resilient':
        return 'bg-emerald-950/80 text-emerald-300 border-emerald-800/80';
    }
  };

  return (
    <div className="space-y-6">
      {/* Toast Notification */}
      {showImportToast && (
        <div className="fixed bottom-6 right-6 z-50 p-4 rounded-xl bg-slate-900 border border-cyan-500/50 text-white shadow-2xl flex items-center gap-3 animate-bounce">
          <Upload className="w-5 h-5 text-cyan-400" />
          <div className="text-xs">
            <span className="font-bold text-cyan-300">Active Directory & CSV Sync Successful!</span>
            <p className="text-slate-400">Synchronized 18 employee records with automated email & phone attributes.</p>
          </div>
        </div>
      )}

      {/* Header & Controls */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 p-6 rounded-2xl bg-gradient-to-r from-slate-900 via-indigo-950/20 to-slate-900 border border-slate-800">
        <div>
          <div className="flex items-center gap-2 text-cyan-400 text-xs font-bold uppercase tracking-wider mb-1">
            <Users className="w-4 h-4" /> Feature 2: Human Attack Surface Directory
          </div>
          <h2 className="text-xl font-extrabold text-white">Employee Data Collection & Profiling</h2>
          <p className="text-xs text-slate-400 mt-1 max-w-2xl">
            Central repository of corporate personnel records (email, phone, department, role) correlated with psychological vulnerability indices and simulation outcomes.
          </p>
        </div>

        <div className="flex items-center gap-2 flex-wrap">
          <button
            onClick={handleSimulateCSVImport}
            className="flex items-center gap-1.5 px-3 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-medium border border-slate-700 transition-colors"
          >
            <Upload className="w-3.5 h-3.5 text-cyan-400" />
            <span>Import CSV / AD</span>
          </button>

          <button
            onClick={() => setShowAddModal(true)}
            className="flex items-center gap-2 px-4 py-2 rounded-xl bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 text-white font-semibold text-xs shadow-lg shadow-cyan-500/20 transition-all"
          >
            <UserPlus className="w-4 h-4" />
            <span>Add Target Employee</span>
          </button>
        </div>
      </div>

      {/* Search & Filters */}
      <div className="grid grid-cols-1 sm:grid-cols-12 gap-3 p-4 bg-slate-900/60 rounded-xl border border-slate-800 text-xs">
        <div className="sm:col-span-5 relative">
          <Search className="w-4 h-4 absolute left-3 top-2.5 text-slate-500" />
          <input
            type="text"
            placeholder="Search employees by name, email, role, or title..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="w-full bg-slate-950 border border-slate-800 rounded-lg pl-9 pr-3 py-2 text-white placeholder-slate-500 focus:outline-none focus:border-cyan-500"
          />
        </div>

        <div className="sm:col-span-3">
          <select
            value={deptFilter}
            onChange={(e) => setDeptFilter(e.target.value)}
            className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-slate-300 focus:outline-none focus:border-cyan-500"
          >
            <option value="All">All Departments</option>
            <option value="Finance">Finance</option>
            <option value="HR">HR</option>
            <option value="Engineering">Engineering</option>
            <option value="Executive">Executive</option>
            <option value="Sales & Marketing">Sales & Marketing</option>
            <option value="Legal & Compliance">Legal & Compliance</option>
            <option value="Customer Support">Customer Support</option>
          </select>
        </div>

        <div className="sm:col-span-2">
          <select
            value={tierFilter}
            onChange={(e) => setTierFilter(e.target.value)}
            className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-slate-300 focus:outline-none focus:border-cyan-500"
          >
            <option value="All">All Risk Tiers</option>
            <option value="Critical">Critical</option>
            <option value="High">High</option>
            <option value="Medium">Medium</option>
            <option value="Resilient">Resilient</option>
          </select>
        </div>

        <div className="sm:col-span-2 flex items-center justify-end text-slate-400 text-xs font-mono">
          Showing {filteredEmployees.length} of {employees.length}
        </div>
      </div>

      {/* Employee List Table */}
      <div className="bg-slate-900/80 border border-slate-800 rounded-2xl overflow-hidden shadow-xl">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-950/70 border-b border-slate-800 text-slate-400 uppercase tracking-wider font-semibold">
              <tr>
                <th className="py-3 px-4">Employee Details</th>
                <th className="py-3 px-4">Contact Info</th>
                <th className="py-3 px-4">Cluster & Behavioral Group</th>
                <th className="py-3 px-4 text-center">Security Score</th>
                <th className="py-3 px-4">Risk Tier</th>
                <th className="py-3 px-4">Key Vulnerabilities</th>
                <th className="py-3 px-4 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60">
              {filteredEmployees.map((emp) => {
                return (
                  <tr key={emp.id} className="hover:bg-slate-800/40 transition-colors group">
                    {/* Employee Profile */}
                    <td className="py-3.5 px-4">
                      <div className="flex items-center gap-3">
                        <img
                          src={emp.avatar}
                          alt={emp.name}
                          className="w-9 h-9 rounded-full object-cover border border-slate-700 shrink-0"
                        />
                        <div>
                          <div className="font-bold text-white text-sm group-hover:text-cyan-300 transition-colors">
                            {emp.name}
                          </div>
                          <div className="text-[11px] text-slate-400">{emp.role}</div>
                          <div className="text-[10px] text-cyan-400 font-mono mt-0.5">🏢 {emp.department}</div>
                        </div>
                      </div>
                    </td>

                    {/* Contact Info */}
                    <td className="py-3.5 px-4 font-mono text-[11px] text-slate-300">
                      <div className="flex items-center gap-1.5 text-slate-300">
                        <Mail className="w-3 h-3 text-slate-500" />
                        <span>{emp.email}</span>
                      </div>
                      <div className="flex items-center gap-1.5 text-slate-400 mt-1">
                        <Phone className="w-3 h-3 text-slate-500" />
                        <span>{emp.phone}</span>
                      </div>
                    </td>

                    {/* Cluster */}
                    <td className="py-3.5 px-4">
                      <div className="text-xs font-semibold text-slate-200">{emp.clusterName}</div>
                      <div className="flex items-center gap-1 mt-1 flex-wrap">
                        {emp.tags.slice(0, 2).map((t, idx) => (
                          <span key={idx} className="px-1.5 py-0.2 bg-slate-800 text-slate-400 rounded text-[9px] border border-slate-700">
                            {t}
                          </span>
                        ))}
                      </div>
                    </td>

                    {/* Security Score */}
                    <td className="py-3.5 px-4 text-center">
                      <div className={`inline-block font-mono font-bold text-sm px-2.5 py-1 rounded-lg ${
                        emp.riskScore < 40 
                          ? 'bg-rose-950/80 text-rose-400 border border-rose-800/60'
                          : emp.riskScore < 70
                          ? 'bg-amber-950/80 text-amber-400 border border-amber-800/60'
                          : 'bg-emerald-950/80 text-emerald-400 border border-emerald-800/60'
                      }`}>
                        {emp.riskScore} / 100
                      </div>
                      <div className="text-[10px] text-slate-500 mt-1">
                        {emp.stats.compromiseRate}% fail rate
                      </div>
                    </td>

                    {/* Risk Tier */}
                    <td className="py-3.5 px-4">
                      <span className={`px-2.5 py-1 rounded-full text-[10px] font-bold border uppercase tracking-wider ${getTierBadge(emp.riskTier)}`}>
                        {emp.riskTier}
                      </span>
                    </td>

                    {/* Key Vulnerability Bars */}
                    <td className="py-3.5 px-4 min-w-[140px]">
                      <div className="space-y-1">
                        <div className="flex items-center justify-between text-[10px]">
                          <span className="text-slate-400">Urgency Bias</span>
                          <span className="font-mono text-slate-300">{emp.vulnerabilities.urgencyBias}%</span>
                        </div>
                        <div className="w-full h-1.5 bg-slate-800 rounded-full overflow-hidden">
                          <div
                            className={`h-full ${emp.vulnerabilities.urgencyBias > 65 ? 'bg-rose-500' : 'bg-cyan-500'}`}
                            style={{ width: `${emp.vulnerabilities.urgencyBias}%` }}
                          />
                        </div>

                        <div className="flex items-center justify-between text-[10px] mt-1">
                          <span className="text-slate-400">Authority Deference</span>
                          <span className="font-mono text-slate-300">{emp.vulnerabilities.authorityDeference}%</span>
                        </div>
                        <div className="w-full h-1.5 bg-slate-800 rounded-full overflow-hidden">
                          <div
                            className={`h-full ${emp.vulnerabilities.authorityDeference > 65 ? 'bg-amber-500' : 'bg-indigo-500'}`}
                            style={{ width: `${emp.vulnerabilities.authorityDeference}%` }}
                          />
                        </div>
                      </div>
                    </td>

                    {/* Actions */}
                    <td className="py-3.5 px-4 text-right">
                      <div className="flex items-center justify-end gap-1.5">
                        <button
                          onClick={() => onSelectEmployee(emp)}
                          className="flex items-center gap-1 px-2.5 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-medium border border-slate-700 transition-colors"
                          title="View Radar Scorecard"
                        >
                          <Eye className="w-3.5 h-3.5 text-cyan-400" />
                          <span>Profile</span>
                        </button>

                        <button
                          onClick={() => onLaunchTargetedAttack(emp)}
                          className="flex items-center gap-1 px-2.5 py-1.5 rounded-lg bg-rose-600/20 hover:bg-rose-600/30 text-rose-300 text-xs font-medium border border-rose-700/50 transition-colors"
                          title="Launch Adaptive Attack on this Target"
                        >
                          <Crosshair className="w-3.5 h-3.5 text-rose-400" />
                          <span>Simulate</span>
                        </button>
                      </div>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>

      {/* Modal: Add Employee Data */}
      {showAddModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-sm">
          <div className="relative w-full max-w-lg bg-[#0c1220] border border-cyan-500/30 rounded-2xl p-6 shadow-2xl">
            <div className="flex items-center justify-between pb-3 border-b border-slate-800">
              <div className="flex items-center gap-2">
                <UserPlus className="w-5 h-5 text-cyan-400" />
                <h3 className="text-base font-bold text-white">Collect New Employee Details</h3>
              </div>
              <button
                onClick={() => setShowAddModal(false)}
                className="text-slate-400 hover:text-white"
              >
                ✕
              </button>
            </div>

            <form onSubmit={handleAddSubmit} className="mt-4 space-y-4 text-xs">
              <div>
                <label className="block text-slate-300 font-semibold mb-1">Employee Full Name</label>
                <input
                  type="text"
                  placeholder="e.g. Rachel Sterling"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  required
                  className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white focus:outline-none focus:border-cyan-500"
                />
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div>
                  <label className="block text-slate-300 font-semibold mb-1">Corporate Email Address</label>
                  <input
                    type="email"
                    placeholder="r.sterling@novatech-corp.com"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    required
                    className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white focus:outline-none focus:border-cyan-500"
                  />
                </div>

                <div>
                  <label className="block text-slate-300 font-semibold mb-1">Corporate Phone Number / Ext</label>
                  <input
                    type="text"
                    placeholder="+1 (555) 789-1122"
                    value={phone}
                    onChange={(e) => setPhone(e.target.value)}
                    className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white focus:outline-none focus:border-cyan-500"
                  />
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div>
                  <label className="block text-slate-300 font-semibold mb-1">Department</label>
                  <select
                    value={department}
                    onChange={(e) => setDepartment(e.target.value as Employee['department'])}
                    className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white focus:outline-none focus:border-cyan-500"
                  >
                    <option value="Finance">Finance</option>
                    <option value="HR">HR</option>
                    <option value="Engineering">Engineering</option>
                    <option value="Executive">Executive</option>
                    <option value="Sales & Marketing">Sales & Marketing</option>
                    <option value="Legal & Compliance">Legal & Compliance</option>
                    <option value="Customer Support">Customer Support</option>
                  </select>
                </div>

                <div>
                  <label className="block text-slate-300 font-semibold mb-1">Organizational Role / Title</label>
                  <input
                    type="text"
                    placeholder="e.g. Accounts Payable Auditor"
                    value={role}
                    onChange={(e) => setRole(e.target.value)}
                    className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white focus:outline-none focus:border-cyan-500"
                  />
                </div>
              </div>

              <div>
                <label className="block text-slate-300 font-semibold mb-1">Security Sensitivity Tags (comma-separated)</label>
                <input
                  type="text"
                  placeholder="Handles PII, Access to AWS Root, Frequent Travel"
                  value={tags}
                  onChange={(e) => setTags(e.target.value)}
                  className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white focus:outline-none focus:border-cyan-500"
                />
              </div>

              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setShowAddModal(false)}
                  className="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-lg font-semibold"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-4 py-2 bg-cyan-600 hover:bg-cyan-500 text-white rounded-lg font-semibold shadow-md shadow-cyan-600/30"
                >
                  Save & Ingest into Pipeline
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
