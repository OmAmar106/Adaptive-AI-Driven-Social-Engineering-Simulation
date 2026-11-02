import React, { useState, useEffect } from 'react';
import { Navbar } from './components/Navbar';
import { WireframeHome } from './components/WireframeHome';
import { NewRequestFlow } from './components/NewRequestFlow';
import { RazorpayModal } from './components/RazorpayModal';
import { PastRequestsView } from './components/PastRequestsView';
import { DetailedReportView } from './components/DetailedReportView';
import { AIChatbotView } from './components/AIChatbotView';
import { ProtectionGuideView } from './components/ProtectionGuideView';
import { AuthModal } from './components/AuthModal';

import { INITIAL_WIREFRAME_REQUESTS } from './data/wireframeData';
import { WireframePastRequest } from './types';

export function App() {
  // Navigation View State (matching Image 2 Wireframe Flow)
  const [currentView, setCurrentView] = useState<'home' | 'past-requests' | 'new-request' | 'detailed-report' | 'ai-chatbot' | 'protection'>('home');

  // Theme Management (Light <-> Dark with smooth 400ms transition)
  const [theme, setTheme] = useState<'dark' | 'light'>(() => {
    const saved = localStorage.getItem('aegisphish-theme');
    return (saved === 'light' || saved === 'dark') ? saved : 'dark';
  });

  // Requests Data State (Matching Image 2: "dd/mm/yyyy description status")
  const [pastRequests, setPastRequests] = useState<WireframePastRequest[]>(INITIAL_WIREFRAME_REQUESTS);
  const [selectedRequest, setSelectedRequest] = useState<WireframePastRequest>(INITIAL_WIREFRAME_REQUESTS[0]);

  // Payment Portal Modal State (Matching Image 2: "Payment Portal — Razorpay")
  const [isRazorpayOpen, setIsRazorpayOpen] = useState(false);
  const [pendingPaymentData, setPendingPaymentData] = useState<{
    description: string;
    employees: any[];
    amount: number;
  } | null>(null);

  // Auth Modal State (Matching Image 2: "Signup | Login")
  const [isAuthOpen, setIsAuthOpen] = useState(false);
  const [currentUser, setCurrentUser] = useState<{ name: string; email: string; company: string } | null>(null);

  // Sync theme with HTML document class
  useEffect(() => {
    if (theme === 'dark') {
      document.documentElement.classList.add('dark');
    } else {
      document.documentElement.classList.remove('dark');
    }
    localStorage.setItem('aegisphish-theme', theme);
  }, [theme]);

  const handleToggleTheme = () => {
    document.documentElement.classList.add('theme-transitioning');
    setTheme(prev => (prev === 'dark' ? 'light' : 'dark'));
    setTimeout(() => {
      document.documentElement.classList.remove('theme-transitioning');
    }, 450);
  };

  // Flow: New Request -> Pay button clicked -> Open Razorpay Modal
  const handleProceedToPayment = (data: { description: string; employees: any[]; amount: number }) => {
    setPendingPaymentData(data);
    setIsRazorpayOpen(true);
  };

  // Flow: Razorpay Payment Success -> Push Request into Redis/Database -> Open Past Requests
  const handlePaymentSuccess = () => {
    if (!pendingPaymentData) return;

    const today = new Date();
    const formattedDate = `${String(today.getDate()).padStart(2, '0')}/${String(today.getMonth() + 1).padStart(2, '0')}/${today.getFullYear()}`;

    const newRequest: WireframePastRequest = {
      id: `req-${Date.now()}`,
      date: formattedDate,
      description: pendingPaymentData.description,
      status: 'In Progress',
      targetCount: pendingPaymentData.employees.length,
      detectionRate: 65,
      compromiseRate: 18,
      avgResponseTimeSec: 110,
      callRecordings: [
        {
          id: `rec-${Date.now()}`,
          name: pendingPaymentData.employees[0]?.name || 'Target Lead',
          time: '14:30',
          duration: '01:05',
          phone: pendingPaymentData.employees[0]?.phone || '+1 (555) 000-0000',
          scenario: 'Urgent Wire Exception Release',
          status: 'Suspicious',
          scriptText: 'AI Caller initiated voice vishing verification drill.'
        }
      ],
      mailsSent: pendingPaymentData.employees.map((emp, i) => ({
        id: `mail-${Date.now()}-${i}`,
        name: emp.name,
        time: '14:15',
        email: emp.email,
        subject: 'URGENT: Corporate Verification Required',
        content: `Dear ${emp.name}, please verify your session credentials immediately to avoid account lock.`,
        response: i % 2 === 0 ? 'Link Clicked' : 'Ignored',
        reported: i % 2 !== 0
      }))
    };

    setPastRequests([newRequest, ...pastRequests]);
    setSelectedRequest(newRequest);
    setIsRazorpayOpen(false);
    setPendingPaymentData(null);
    setCurrentView('past-requests');
  };

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-[#060a12] text-slate-900 dark:text-slate-100 flex flex-col font-sans relative overflow-x-hidden transition-colors duration-400">
      
      {/* Background Cyber Grid Pattern */}
      <div className="fixed inset-0 cyber-grid pointer-events-none z-0" />

      {/* Ambient Lighting Orbs */}
      <div className="fixed -top-40 -left-40 w-96 h-96 bg-cyan-500/10 rounded-full blur-[128px] pointer-events-none z-0" />
      <div className="fixed top-1/2 -right-40 w-96 h-96 bg-indigo-500/10 rounded-full blur-[128px] pointer-events-none z-0" />

      {/* Clean Uncluttered Navbar matching Wireframe */}
      <Navbar
        currentView={currentView}
        onSelectView={(v: any) => setCurrentView(v)}
        theme={theme}
        onToggleTheme={handleToggleTheme}
        onOpenAuth={() => setIsAuthOpen(true)}
      />

      {/* Main Container according to Wireframe Screen Flow */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-6 relative z-10">
        
        {/* Screen 1: Home Dashboard with 3 Core Actions */}
        {currentView === 'home' && (
          <WireframeHome
            onNavigate={(v: any) => setCurrentView(v)}
            pastRequestsCount={pastRequests.length}
          />
        )}

        {/* Screen 2: Request a New Test (Upload Employee Data & Pay) */}
        {currentView === 'new-request' && (
          <NewRequestFlow
            onBack={() => setCurrentView('home')}
            onProceedToPayment={handleProceedToPayment}
          />
        )}

        {/* Screen 3: Past Requests Table */}
        {currentView === 'past-requests' && (
          <PastRequestsView
            requests={pastRequests}
            onOpenReport={(req) => {
              setSelectedRequest(req);
              setCurrentView('detailed-report');
            }}
            onOpenChatbot={(req) => {
              setSelectedRequest(req);
              setCurrentView('ai-chatbot');
            }}
            onNewRequest={() => setCurrentView('new-request')}
          />
        )}

        {/* Screen 4: Detailed Report (Analytics + Call Recordings + Mails Sent + PRINT) */}
        {currentView === 'detailed-report' && (
          <DetailedReportView
            request={selectedRequest}
            onBack={() => setCurrentView('past-requests')}
            onOpenChatbot={(req) => {
              setSelectedRequest(req);
              setCurrentView('ai-chatbot');
            }}
          />
        )}

        {/* Screen 5: AI Chatbot (Ask about employee's reaction against cyber attack) */}
        {currentView === 'ai-chatbot' && (
          <AIChatbotView
            request={selectedRequest}
            onBack={() => setCurrentView('past-requests')}
          />
        )}

        {/* Screen 6: Protection against Cyber Attacks */}
        {currentView === 'protection' && (
          <ProtectionGuideView
            onBack={() => setCurrentView('home')}
            onRequestTest={() => setCurrentView('new-request')}
          />
        )}
      </main>

      {/* Payment Portal Modal: Razorpay (UPI, Cards, Netbanking) */}
      {isRazorpayOpen && pendingPaymentData && (
        <RazorpayModal
          amount={pendingPaymentData.amount}
          description={pendingPaymentData.description}
          onSuccess={handlePaymentSuccess}
          onCancel={() => {
            setIsRazorpayOpen(false);
            setPendingPaymentData(null);
          }}
        />
      )}

      {/* Auth Modal: Signup | Login matching wireframe top left */}
      <AuthModal
        isOpen={isAuthOpen}
        onClose={() => setIsAuthOpen(false)}
        onLoginSuccess={(user) => {
          setCurrentUser(user);
          alert(`Welcome back, ${user.name}! Connected to ${user.company}.`);
        }}
      />

      {/* Footer */}
      <footer className="border-t border-slate-200 dark:border-slate-800 bg-white/50 dark:bg-slate-950/50 py-4 text-center text-xs text-slate-500 transition-colors">
        <div className="max-w-7xl mx-auto px-4 flex flex-col sm:flex-row items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <span className="w-2 h-2 rounded-full bg-cyan-500" />
            <span className="font-semibold text-slate-700 dark:text-slate-300">AegisPhish AI</span>
            <span>— Social Engineering Simulation Platform</span>
          </div>
          <div>
            Aligned with Wireframe Architecture & Payment Gateways
          </div>
        </div>
      </footer>
    </div>
  );
}

export default App;
