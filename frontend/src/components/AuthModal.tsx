import React, { useState } from 'react';
import { ShieldCheck, Mail, Lock, Building, X, ArrowRight } from 'lucide-react';

interface AuthModalProps {
  isOpen: boolean;
  onClose: () => void;
  onLoginSuccess: (user: { name: string; email: string; company: string }) => void;
}

export const AuthModal: React.FC<AuthModalProps> = ({
  isOpen,
  onClose,
  onLoginSuccess,
}) => {
  const [isSignup, setIsSignup] = useState(false);
  const [name, setName] = useState('Alexander Vance');
  const [email, setEmail] = useState('a.vance@novatech-corp.com');
  const [company, setCompany] = useState('NovaTech Global Enterprises');
  const [password, setPassword] = useState('••••••••••••');

  if (!isOpen) return null;

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onLoginSuccess({
      name: isSignup ? name : 'Alexander Vance (CISO)',
      email,
      company
    });
    onClose();
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm">
      <div className="relative w-full max-w-md bg-[#ffffff] dark:bg-[#16171b] border border-[#ded9cc] dark:border-white/[0.12] rounded-md p-6 shadow-elevated space-y-4 text-[#18191c] dark:text-[#edebe6]">
        
        {/* Header */}
        <div className="flex items-center justify-between pb-3 border-b border-[#ded9cc] dark:border-white/[0.08]">
          <div className="flex items-center gap-2.5">
            <div className="w-7 h-7 rounded-sm bg-[#18191c] dark:bg-[#20232b] text-petrol-500 border border-[#ded9cc] dark:border-white/[0.1] flex items-center justify-center">
              <ShieldCheck className="w-4 h-4" />
            </div>
            <div>
              <h3 className="text-sm font-bold tracking-tight">
                {isSignup ? 'Register Corporate Tenant' : 'CISO Security Portal Authentication'}
              </h3>
              <p className="text-[10px] font-mono text-[#737067] dark:text-[#888d9c]">
                AegisPhish Defense Framework
              </p>
            </div>
          </div>

          <button
            onClick={onClose}
            className="p-1 rounded-sm text-[#737067] hover:text-[#18191c] dark:hover:text-white active:scale-[0.98] transition-all cursor-pointer"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* Tab switch */}
        <div className="flex bg-[#edebe4]/60 dark:bg-[#121317] p-1 rounded-sm border border-[#ded9cc] dark:border-white/[0.06] text-xs font-semibold">
          <button
            type="button"
            onClick={() => setIsSignup(false)}
            className={`flex-1 py-1 rounded-sm transition-all active:scale-[0.98] cursor-pointer ${
              !isSignup
                ? 'bg-[#ffffff] dark:bg-[#22252e] shadow-micro text-[#18191c] dark:text-[#edebe6] border border-[#ded9cc] dark:border-white/[0.1]'
                : 'text-[#737067] dark:text-[#888d9c] hover:text-[#18191c] dark:hover:text-white'
            }`}
          >
            Sign In
          </button>
          <button
            type="button"
            onClick={() => setIsSignup(true)}
            className={`flex-1 py-1 rounded-sm transition-all active:scale-[0.98] cursor-pointer ${
              isSignup
                ? 'bg-[#ffffff] dark:bg-[#22252e] shadow-micro text-[#18191c] dark:text-[#edebe6] border border-[#ded9cc] dark:border-white/[0.1]'
                : 'text-[#737067] dark:text-[#888d9c] hover:text-[#18191c] dark:hover:text-white'
            }`}
          >
            Create Tenant
          </button>
        </div>

        <form onSubmit={handleSubmit} className="space-y-3 text-xs">
          {isSignup && (
            <div className="space-y-1">
              <label className="block text-[11px] font-mono uppercase text-[#737067] dark:text-[#888d9c]">Representative Name</label>
              <input
                type="text"
                value={name}
                onChange={(e) => setName(e.target.value)}
                required
                className="w-full bg-[#fbfbf9] dark:bg-[#121317] border border-[#ded9cc] dark:border-white/[0.1] rounded-sm px-3 py-2 text-[#18191c] dark:text-[#edebe6]"
              />
            </div>
          )}

          <div className="space-y-1">
            <label className="block text-[11px] font-mono uppercase text-[#737067] dark:text-[#888d9c]">Enterprise Organization</label>
            <div className="relative">
              <Building className="w-3.5 h-3.5 absolute left-3 top-2.5 text-[#737067]" />
              <input
                type="text"
                value={company}
                onChange={(e) => setCompany(e.target.value)}
                required
                className="w-full bg-[#fbfbf9] dark:bg-[#121317] border border-[#ded9cc] dark:border-white/[0.1] rounded-sm pl-8 pr-3 py-2 text-[#18191c] dark:text-[#edebe6]"
              />
            </div>
          </div>

          <div className="space-y-1">
            <label className="block text-[11px] font-mono uppercase text-[#737067] dark:text-[#888d9c]">Corporate Email</label>
            <div className="relative">
              <Mail className="w-3.5 h-3.5 absolute left-3 top-2.5 text-[#737067]" />
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
                className="w-full bg-[#fbfbf9] dark:bg-[#121317] border border-[#ded9cc] dark:border-white/[0.1] rounded-sm pl-8 pr-3 py-2 text-[#18191c] dark:text-[#edebe6] font-mono text-xs"
              />
            </div>
          </div>

          <div className="space-y-1">
            <label className="block text-[11px] font-mono uppercase text-[#737067] dark:text-[#888d9c]">Access Key / Password</label>
            <div className="relative">
              <Lock className="w-3.5 h-3.5 absolute left-3 top-2.5 text-[#737067]" />
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                className="w-full bg-[#fbfbf9] dark:bg-[#121317] border border-[#ded9cc] dark:border-white/[0.1] rounded-sm pl-8 pr-3 py-2 text-[#18191c] dark:text-[#edebe6]"
              />
            </div>
          </div>

          <button
            type="submit"
            className="w-full py-2.5 rounded-sm bg-petrol-700 dark:bg-petrol-600 hover:bg-petrol-800 dark:hover:bg-petrol-500 text-white font-bold text-xs shadow-micro border border-petrol-800 dark:border-petrol-400 active:scale-[0.98] transition-all flex items-center justify-center gap-1.5 mt-3 cursor-pointer"
          >
            <span>{isSignup ? 'Complete Tenant Registration' : 'Authorize Security Session'}</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </button>
        </form>
      </div>
    </div>
  );
};
