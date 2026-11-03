import React, { useState } from 'react';
import { 
  Upload, 
  Trash2, 
  CreditCard, 
  ArrowLeft,
  CheckCircle2,
  FileSpreadsheet,
  Plus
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
  const [description, setDescription] = useState('Q4 Multi-Vector Phishing & AI Vishing Resilience Audit');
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
      setFileUploadedMsg(`Roster ingested from "${e.target.files[0].name}" (+2 employees appended).`);
      setEmployees(prev => [
        ...prev,
        { name: 'Jordan Brooks', email: 'jordan.brooks@novatech-corp.com', phone: '+1 (555) 789-0123', department: 'Sales' },
        { name: 'Chloe Zhang', email: 'chloe.zhang@novatech-corp.com', phone: '+1 (555) 890-1234', department: 'Support' }
      ]);
      setTimeout(() => setFileUploadedMsg(''), 4500);
    }
  };

  const amountPerEmployee = 499; // INR
  const totalAmount = employees.length * amountPerEmployee;

  const handlePayClick = (e: React.FormEvent) => {
    e.preventDefault();
    if (employees.length === 0) {
      alert('Please provide at least one target employee email and phone number.');
      return;
    }
    onProceedToPayment({
      description,
      employees,
      amount: totalAmount
    });
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6 py-2">
      
      {/* Editorial Breadcrumb / Header */}
      <div className="flex items-center gap-3 border-b border-[#ded9cc] dark:border-white/[0.08] pb-4">
        <button
          onClick={onBack}
          className="p-1.5 rounded-sm bg-[#ffffff] dark:bg-[#1a1c22] hover:bg-[#edebe4] dark:hover:bg-[#23262f] border border-[#ded9cc] dark:border-white/[0.1] text-[#4b4e57] dark:text-[#a5abb8] active:scale-[0.98] transition-all duration-200 ease-out cursor-pointer"
          title="Back to Console"
        >
          <ArrowLeft className="w-4 h-4" />
        </button>
        <div>
          <div className="font-mono text-[10px] tracking-wider uppercase text-[#737067] dark:text-[#888d9c]">
            Assessment Commission // Wireframe Flow Step 02
          </div>
          <h2 className="text-xl font-bold tracking-tight text-[#18191c] dark:text-[#edebe6]">
            Commission a New Security Simulation
          </h2>
        </div>
      </div>

      <form onSubmit={handlePayClick} className="space-y-6">
        
        {/* Assessment Description */}
        <div className="cyber-card p-5 sm:p-6 rounded-md space-y-2 border">
          <label className="block text-[11px] font-mono uppercase tracking-wider text-[#737067] dark:text-[#888d9c] font-semibold">
            Assessment Title & Operational Scope
          </label>
          <input
            type="text"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            required
            className="w-full bg-[#fbfbf9] dark:bg-[#121317] border border-[#ded9cc] dark:border-white/[0.1] rounded-sm px-3.5 py-2.5 text-xs font-medium text-[#18191c] dark:text-[#edebe6] focus:border-petrol-600 focus:outline-none transition-colors"
            placeholder="e.g. Q4 Executive Whaling & Urgent Wire Fraud Simulation"
          />
        </div>

        {/* Upload Employee Data matching Wireframe */}
        <div className="cyber-card p-5 sm:p-6 rounded-md space-y-5 border">
          
          <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 pb-4 border-b border-[#ded9cc] dark:border-white/[0.08]">
            <div>
              <h3 className="text-sm font-bold text-[#18191c] dark:text-[#edebe6]">
                Target Cohort Roster (Email & Phone Numbers)
              </h3>
              <p className="text-xs text-[#636773] dark:text-[#8f94a3] mt-0.5">
                Ingest staff records via CSV/XLSX or manually stage entries below.
              </p>
            </div>

            <label className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-sm bg-[#ffffff] dark:bg-[#1f2229] hover:bg-[#edebe4] dark:hover:bg-[#282b35] text-[#18191c] dark:text-[#edebe6] border border-[#ded9cc] dark:border-white/[0.14] text-xs font-semibold cursor-pointer active:scale-[0.98] transition-all duration-200 ease-out shadow-micro">
              <Upload className="w-3.5 h-3.5 text-petrol-600 dark:text-petrol-400" />
              <span>Import CSV / Excel</span>
              <input
                type="file"
                accept=".csv,.xlsx,.txt"
                onChange={handleSimulateCSVUpload}
                className="hidden"
              />
            </label>
          </div>

          {fileUploadedMsg && (
            <div className="p-3 rounded-sm bg-sage-50 dark:bg-sage-950/40 border border-sage-300 dark:border-sage-800 text-sage-800 dark:text-sage-300 text-xs flex items-center gap-2 font-mono">
              <CheckCircle2 className="w-4 h-4 shrink-0 text-sage-600" />
              <span>{fileUploadedMsg}</span>
            </div>
          )}

          {/* Quick Manual Entry Strip */}
          <div className="grid grid-cols-1 sm:grid-cols-12 gap-2 text-xs">
            <input
              type="text"
              placeholder="Full Name"
              value={newName}
              onChange={(e) => setNewName(e.target.value)}
              className="sm:col-span-3 bg-[#fbfbf9] dark:bg-[#121317] border border-[#ded9cc] dark:border-white/[0.1] rounded-sm px-3 py-2 text-[#18191c] dark:text-[#edebe6]"
            />
            <input
              type="email"
              placeholder="Email (required)"
              value={newEmail}
              onChange={(e) => setNewEmail(e.target.value)}
              className="sm:col-span-4 bg-[#fbfbf9] dark:bg-[#121317] border border-[#ded9cc] dark:border-white/[0.1] rounded-sm px-3 py-2 text-[#18191c] dark:text-[#edebe6]"
            />
            <input
              type="text"
              placeholder="Phone (+1...)"
              value={newPhone}
              onChange={(e) => setNewPhone(e.target.value)}
              className="sm:col-span-3 bg-[#fbfbf9] dark:bg-[#121317] border border-[#ded9cc] dark:border-white/[0.1] rounded-sm px-3 py-2 text-[#18191c] dark:text-[#edebe6]"
            />
            <button
              type="button"
              onClick={handleAddRow}
              className="sm:col-span-2 px-3 py-2 bg-[#ffffff] dark:bg-[#20232b] hover:bg-[#edebe4] dark:hover:bg-[#292c36] text-[#18191c] dark:text-[#edebe6] border border-[#ded9cc] dark:border-white/[0.1] rounded-sm font-semibold text-xs active:scale-[0.98] transition-all duration-200 ease-out cursor-pointer"
            >
              + Stage Row
            </button>
          </div>

          {/* Target Ledger Table */}
          <div className="overflow-x-auto border border-[#ded9cc] dark:border-white/[0.08] rounded-sm">
            <table className="w-full text-left text-xs">
              <thead className="bg-[#edebe4]/60 dark:bg-[#121317] border-b border-[#ded9cc] dark:border-white/[0.08] text-[#78756c] dark:text-[#7f8493] uppercase font-mono text-[10px] tracking-wider">
                <tr>
                  <th className="py-2 px-3">Subject Name</th>
                  <th className="py-2 px-3">Corporate Email</th>
                  <th className="py-2 px-3">Phone Line</th>
                  <th className="py-2 px-3">Department</th>
                  <th className="py-2 px-3 text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#ded9cc]/60 dark:divide-white/[0.04]">
                {employees.map((emp, idx) => (
                  <tr key={idx} className="hover:bg-[#edebe4]/30 dark:hover:bg-white/[0.02] transition-colors">
                    <td className="py-2.5 px-3 font-medium text-[#18191c] dark:text-[#edebe6]">
                      {emp.name}
                    </td>
                    <td className="py-2.5 px-3 font-mono text-petrol-700 dark:text-petrol-400">
                      {emp.email}
                    </td>
                    <td className="py-2.5 px-3 font-mono text-[#5f636f] dark:text-[#9ea3b1]">
                      {emp.phone}
                    </td>
                    <td className="py-2.5 px-3 text-[#5f636f] dark:text-[#9ea3b1]">
                      {emp.department}
                    </td>
                    <td className="py-2.5 px-3 text-right">
                      <button
                        type="button"
                        onClick={() => handleRemoveRow(idx)}
                        className="text-[#8f94a3] hover:text-crimson-600 dark:hover:text-crimson-400 p-1 active:scale-[0.98] transition-all"
                        title="Remove Target"
                      >
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* Pricing Ledger & Pay with Razorpay CTA */}
          <div className="pt-4 flex flex-col sm:flex-row items-center justify-between gap-4 border-t border-[#ded9cc] dark:border-white/[0.08]">
            <div className="space-y-0.5">
              <span className="text-[11px] font-mono uppercase text-[#737067] dark:text-[#888d9c] block">
                Total Assessment Scope
              </span>
              <div className="text-sm font-bold text-[#18191c] dark:text-[#edebe6] font-mono">
                {employees.length} Targets × ₹{amountPerEmployee} = <span className="text-petrol-700 dark:text-petrol-400">₹{totalAmount.toLocaleString()} INR</span>
              </div>
            </div>

            {/* Tactile Pay Button matching Wireframe */}
            <button
              type="submit"
              className="w-full sm:w-auto px-6 py-2.5 rounded-sm bg-petrol-700 dark:bg-petrol-600 hover:bg-petrol-800 dark:hover:bg-petrol-500 text-white font-bold text-xs shadow-micro border border-petrol-800 dark:border-petrol-400 active:scale-[0.98] transition-all duration-200 ease-out flex items-center justify-center gap-2 cursor-pointer"
            >
              <CreditCard className="w-3.5 h-3.5" />
              <span>Proceed to Razorpay Settlement</span>
            </button>
          </div>
        </div>
      </form>
    </div>
  );
};
