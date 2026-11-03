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
  // Navigation View State (matching Wireframe Flow)
  const [currentView, setCurrentView] = useState<'home' | 'past-requests' | 'new-request' | 'detailed-report' | 'ai-chatbot' | 'protection'>('home');

  // Theme Management (Light <-> Dark with smooth 350ms transition)
  const [theme, setTheme] = useState<'dark' | 'light'>(() => {
    const saved = localStorage.getItem('aegisphish-theme');
    return (saved === 'light' || saved === 'dark') ? saved : 'dark';
  });

  // Requests Data State (Matching Wireframe: "dd/mm/yyyy description status")
  const [pastRequests, setPastRequests] = useState<WireframePastRequest[]>(INITIAL_WIREFRAME_REQUESTS);
  const [selectedRequest, setSelectedRequest] = useState<WireframePastRequest>(INITIAL_WIREFRAME_REQUESTS[0]);

  // Payment Portal Modal State (Matching Wireframe: "Payment Portal — Razorpay")
  const [isRazorpayOpen, setIsRazorpayOpen] = useState(false);
  const [pendingPaymentData, setPendingPaymentData] = useState<{
    description: string;
    employees: any[];
    amount: number;
  } | null>(null);

  // Auth Modal State (Matching Wireframe: "Signup | Login")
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
    }, 380);
  };

  // Flow: New Request -> Pay button clicked -> Open Razorpay Modal
  const handleProceedToPayment = (data: { description: string; employees: any[]; amount: number }) => {
    setPendingPaymentData(data);
    setIsRazorpayOpen(true);
  };

  // Flow: Razorpay Payment Success -> Push Request into Record State -> Open Past Requests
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
      detectionRate: 64,
      compromiseRate: 16,
      avgResponseTimeSec: 104,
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
    <div className="min-h-screen bg-[#f6f5f1] dark:bg-[#101114] text-[#18191c] dark:text-[#edebe6] flex flex-col font-sans relative overflow-x-hidden">
      
      {/* Precision Architectural Hairline Grid */}
      <div className="fixed inset-0 cyber-grid pointer-events-none z-0 opacity-80" />

      {/* Clean Header Bar */}
      <Navbar
        currentView={currentView}
        onSelectView={(v: any) => setCurrentView(v)}
        theme={theme}
        onToggleTheme={handleToggleTheme}
        onOpenAuth={() => setIsAuthOpen(true)}
      />

      {/* Main Content Area */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8 relative z-10">
        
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

      {/* Auth Modal: Signup | Login */}
      <AuthModal
        isOpen={isAuthOpen}
        onClose={() => setIsAuthOpen(false)}
        onLoginSuccess={(user) => {
          setCurrentUser(user);
        }}
      />

      {/* Clean Technical Ledger Footer */}
      <footer className="border-t border-[#ded9cc] dark:border-white/[0.07] bg-[#fbfbf9]/80 dark:bg-[#121317]/80 backdrop-blur-md py-4 text-xs text-[#70747f] dark:text-[#8a8f9c]">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col sm:flex-row items-center justify-between gap-3">
          <div className="flex items-center gap-2.5">
            <span className="w-1.5 h-1.5 rounded-none bg-petrol-600 dark:bg-petrol-500" />
            <span className="font-semibold tracking-tight text-[#18191c] dark:text-[#edebe6]">AegisPhish Defense</span>
            <span className="text-[#a49f93] dark:text-[#4d515c]">/</span>
            <span className="font-mono text-[11px]">SOC AUDIT SPECIFICATION v2.4</span>
          </div>
          <div className="font-mono text-[11px] text-[#868378] dark:text-[#6a6f7b]">
            RESTRICTED // CORPORATE DEFENSIVE SIMULATION TELEMETRY
          </div>
        </div>
      </footer>
    </div>
  );
}

export default App;
