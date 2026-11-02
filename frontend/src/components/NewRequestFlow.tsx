import React, { useState } from 'react';
import { 
  Upload, 
  Plus, 
  Trash2, 
  CreditCard, 
  FileText, 
  CheckCircle2, 
  ShieldAlert, 
  Users, 
  ArrowLeft,
  Mail,
  Phone
} from 'lucide-react';

interface EmployeeRow {
  name: string;
  email: string;
  phone: string;
  department: string;
}

interface NewRequestFlowProps {
  onBack: () => void;
  onProceedToPayment: (data: {
    description: string;
    employees: EmployeeRow[];
    amount: number;
  }) => void;
}

export const NewRequestFlow: React.FC<NewRequestFlowProps> = ({
  onBack,
  onProceedToPayment,
}) => {
  const [description, setDescription] = useState('Q4 Multi-Vector Phishing & AI Vishing Resilience Test');
  const [employees, setEmployees] = useState<EmployeeRow[]>([
    { name: 'Sarah Jenkins', email: 'sarah.jenkins@novatech-corp.com', phone: '+1 (555) 234-8901', department: 'Finance' },
    { name: 'Marcus Vance', email: 'marcus.vance@novatech-corp.com', phone: '+1 (555) 345-6712', department: 'Engineering' },
    { name: 'Elena Rostova', email: 'elena.rostova@novatech-corp.com', phone: '+1 (555) 456-7890', department: 'HR' },
    { name: 'David Kim', email: 'david.kim@novatech-corp.com', phone: '+1 (555) 567-8901', department: 'Executive' },
    { name: 'Aisha Al-Mansoor', email: 'aisha.mansoor@novatech-corp.com', phone: '+1 (555) 678-9012', department: 'Legal' }
  ]);

  const [newName, setNewName] = useState('');
  const [newEmail, setNewEmail] = useState('');
  const [newPhone, setNewPhone] = useState('');
  const [newDept, setNewDept] = useState('Finance');
  const [fileUploadedMsg, setFileUploadedMsg] = useState('');

  const handleAddRow = () => {
    if (!newEmail) return;
    setEmployees([
      ...employees,
      {
        name: newName || 'Employee',
        email: newEmail,
        phone: newPhone || '+1 (555) 000-0000',
        department: newDept
      }
    ]);
    setNewName('');
    setNewEmail('');
    setNewPhone('');
  };

  const handleRemoveRow = (index: number) => {
    setEmployees(employees.filter((_, i) => i !== index));
  };

  const handleSimulateCSVUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setFileUploadedMsg(`Successfully uploaded "${e.target.files[0].name}" with 18 employees!`);
      // Add extra mock employees
      setEmployees(prev => [
        ...prev,
        { name: 'Jordan Brooks', email: 'jordan.brooks@novatech-corp.com', phone: '+1 (555) 789-0123', department: 'Sales' },
        { name: 'Chloe Zhang', email: 'chloe.zhang@novatech-corp.com', phone: '+1 (555) 890-1234', department: 'Support' }
      ]);
      setTimeout(() => setFileUploadedMsg(''), 4000);
    }
  };

  const amountPerEmployee = 499; // INR
  const totalAmount = employees.length * amountPerEmployee;

  const handlePayClick = (e: React.FormEvent) => {
    e.preventDefault();
    if (employees.length === 0) {
      alert('Please provide at least one employee email and phone number.');
      return;
    }
    onProceedToPayment({
      description,
      employees,
      amount: totalAmount
    });
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6 py-4">
      
      {/* Back button & Header */}
      <div className="flex items-center gap-3">
        <button
          onClick={onBack}
          className="p-2 rounded-xl bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-300 transition-colors"
        >
          <ArrowLeft className="w-4 h-4" />
        </button>
        <div>
          <h2 className="text-xl sm:text-2xl font-black text-slate-900 dark:text-white">
            New Assessment Request
          </h2>
          <p className="text-xs text-slate-500 dark:text-slate-400">
            Configure assessment parameters and upload target employee data.
          </p>
        </div>
      </div>

      <form onSubmit={handlePayClick} className="space-y-6">
        
        {/* Test Description */}
        <div className="cyber-card p-6 rounded-3xl space-y-3">
          <label className="block text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300">
            Assessment Title & Directives
          </label>
          <input
            type="text"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            required
            className="w-full bg-slate-50 dark:bg-slate-950 border border-slate-300 dark:border-slate-800 rounded-xl px-4 py-3 text-sm text-slate-900 dark:text-white focus:outline-none focus:border-cyan-500"
            placeholder="e.g. Q4 Executive Whaling & Urgent Wire Fraud Simulation"
          />
        </div>

        {/* Upload Employee Data (Email & No.) matching Image 2 */}
        <div className="cyber-card p-6 rounded-3xl space-y-5">
          <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2 pb-3 border-b border-slate-200 dark:border-slate-800">
            <div>
              <h3 className="text-sm font-bold text-slate-900 dark:text-white">
                Upload Employee Data (Email & Phone Number)
              </h3>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                CSV or Excel format: Name, Email, Phone, Department
              </p>
            </div>

            <label className="inline-flex items-center gap-2 px-3.5 py-2 rounded-xl bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-bold shadow-md shadow-cyan-600/20 cursor-pointer transition-all">
              <Upload className="w-3.5 h-3.5" />
              <span>Browse CSV / Excel</span>
              <input
                type="file"
                accept=".csv,.xlsx,.txt"
                onChange={handleSimulateCSVUpload}
                className="hidden"
              />
            </label>
          </div>

          {fileUploadedMsg && (
            <div className="p-3 rounded-xl bg-emerald-50 dark:bg-emerald-950/60 border border-emerald-300 dark:border-emerald-800 text-emerald-800 dark:text-emerald-300 text-xs flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 shrink-0" />
              <span>{fileUploadedMsg}</span>
            </div>
          )}

          {/* Quick Manual Add Strip */}
          <div className="grid grid-cols-1 sm:grid-cols-12 gap-2 text-xs">
            <input
              type="text"
              placeholder="Full Name"
              value={newName}
              onChange={(e) => setNewName(e.target.value)}
              className="sm:col-span-3 bg-slate-50 dark:bg-slate-950 border border-slate-300 dark:border-slate-800 rounded-xl px-3 py-2 text-slate-900 dark:text-white"
            />
            <input
              type="email"
              placeholder="Email (required)"
              value={newEmail}
              onChange={(e) => setNewEmail(e.target.value)}
              className="sm:col-span-4 bg-slate-50 dark:bg-slate-950 border border-slate-300 dark:border-slate-800 rounded-xl px-3 py-2 text-slate-900 dark:text-white"
            />
            <input
              type="text"
              placeholder="Phone No."
              value={newPhone}
              onChange={(e) => setNewPhone(e.target.value)}
              className="sm:col-span-3 bg-slate-50 dark:bg-slate-950 border border-slate-300 dark:border-slate-800 rounded-xl px-3 py-2 text-slate-900 dark:text-white"
            />
            <button
              type="button"
              onClick={handleAddRow}
              className="sm:col-span-2 px-3 py-2 bg-slate-200 dark:bg-slate-800 hover:bg-slate-300 dark:hover:bg-slate-700 text-slate-800 dark:text-slate-200 rounded-xl font-bold transition-colors"
            >
              + Add
            </button>
          </div>

          {/* Employee Target Table */}
          <div className="overflow-x-auto border border-slate-200 dark:border-slate-800 rounded-2xl">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50 dark:bg-slate-950/80 border-b border-slate-200 dark:border-slate-800 text-slate-500 uppercase tracking-wider font-semibold">
                <tr>
                  <th className="py-2.5 px-3">Name</th>
                  <th className="py-2.5 px-3">Email Address</th>
                  <th className="py-2.5 px-3">Phone Number</th>
                  <th className="py-2.5 px-3">Department</th>
                  <th className="py-2.5 px-3 text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200 dark:divide-slate-800/80">
                {employees.map((emp, idx) => (
                  <tr key={idx} className="hover:bg-slate-50/50 dark:hover:bg-slate-900/40">
                    <td className="py-2.5 px-3 font-semibold text-slate-900 dark:text-white">
                      {emp.name}
                    </td>
                    <td className="py-2.5 px-3 font-mono text-cyan-600 dark:text-cyan-400">
                      {emp.email}
                    </td>
                    <td className="py-2.5 px-3 font-mono text-slate-600 dark:text-slate-300">
                      {emp.phone}
                    </td>
                    <td className="py-2.5 px-3 text-slate-600 dark:text-slate-400">
                      {emp.department}
                    </td>
                    <td className="py-2.5 px-3 text-right">
                      <button
                        type="button"
                        onClick={() => handleRemoveRow(idx)}
                        className="text-rose-500 hover:text-rose-600 p-1"
                        title="Remove"
                      >
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* Total Calculation & Big Green [ PAY ] Button from Image 2 */}
          <div className="pt-4 flex flex-col sm:flex-row items-center justify-between gap-4 border-t border-slate-200 dark:border-slate-800">
            <div>
              <span className="text-xs text-slate-500 dark:text-slate-400 block">Assessment Target Scope:</span>
              <div className="text-base font-bold text-slate-900 dark:text-white">
                {employees.length} Employees × ₹{amountPerEmployee} = <span className="text-emerald-600 dark:text-emerald-400 font-mono">₹{totalAmount.toLocaleString()}</span>
              </div>
            </div>

            {/* Green Pay Button directly matching the wireframe */}
            <button
              type="submit"
              className="w-full sm:w-auto px-8 py-3.5 rounded-2xl bg-emerald-600 hover:bg-emerald-500 text-white font-extrabold text-sm shadow-xl shadow-emerald-600/30 transition-all hover:scale-105 flex items-center justify-center gap-2 cursor-pointer"
            >
              <CreditCard className="w-4 h-4" />
              <span>Pay with Razorpay</span>
            </button>
          </div>
        </div>
      </form>
    </div>
  );
};
