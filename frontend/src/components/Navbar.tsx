import React from 'react';
import { 
  ShieldAlert, 
  Sun, 
  Moon, 
  PlusCircle, 
  FileText, 
  MessageSquare, 
  ShieldCheck, 
  Home,
  User,
  LogIn
} from 'lucide-react';

interface NavbarProps {
  currentView: string;
  onSelectView: (view: string) => void;
  theme: 'dark' | 'light';
  onToggleTheme: () => void;
  onOpenAuth: () => void;
}

export const Navbar: React.FC<NavbarProps> = ({
  currentView,
  onSelectView,
  theme,
  onToggleTheme,
  onOpenAuth,
}) => {
  return (
    <header className="sticky top-0 z-50 bg-white/95 dark:bg-[#070b14]/90 backdrop-blur-xl border-b border-slate-200 dark:border-slate-800 shadow-md dark:shadow-black/40 transition-colors duration-300">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16 gap-4">
          
          {/* Left: Brand Logo (clean, no version tag) */}
          <div 
            onClick={() => onSelectView('home')}
            className="flex items-center gap-3 cursor-pointer group shrink-0"
          >
            <div className="relative flex items-center justify-center w-10 h-10 rounded-xl bg-cyan-500/10 dark:bg-cyan-500/20 border border-cyan-500/40 shadow-md group-hover:scale-105 transition-transform">
              <ShieldAlert className="w-5 h-5 text-cyan-600 dark:text-cyan-400" />
              <span className="absolute -top-1 -right-1 flex h-3 w-3">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-cyan-400 opacity-75"></span>
                <span className="relative inline-flex rounded-full h-3 w-3 bg-cyan-500"></span>
              </span>
            </div>
            <div>
              <div className="font-extrabold text-lg tracking-tight text-slate-900 dark:text-white flex items-center gap-2">
                <span>AegisPhish AI</span>
              </div>
              <p className="text-[11px] text-slate-500 dark:text-slate-400 hidden sm:block font-medium">
                Social Engineering Simulation Platform
              </p>
            </div>
          </div>

          {/* Center: Clean Navigation Links matching the Wireframe */}
          <nav className="hidden md:flex items-center gap-1.5 bg-slate-100 dark:bg-slate-950/80 p-1.5 rounded-2xl border border-slate-200 dark:border-slate-800">
            {[
              { id: 'home', label: 'Dashboard', icon: Home },
              { id: 'past-requests', label: 'View Past Requests', icon: FileText },
              { id: 'new-request', label: 'Request a New Test', icon: PlusCircle },
              { id: 'ai-chatbot', label: 'AI Chatbot', icon: MessageSquare },
              { id: 'protection', label: 'Protection Guide', icon: ShieldCheck },
            ].map((item) => {
              const Icon = item.icon;
              const isActive = currentView === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => onSelectView(item.id)}
                  className={`flex items-center gap-1.5 px-3.5 py-1.5 rounded-xl text-xs font-semibold transition-all duration-200 ${
                    isActive
                      ? 'bg-white dark:bg-cyan-500/20 text-cyan-700 dark:text-cyan-300 shadow-sm border border-slate-200 dark:border-cyan-500/30'
                      : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white hover:bg-slate-200/60 dark:hover:bg-slate-900'
                  }`}
                >
                  <Icon className={`w-3.5 h-3.5 ${isActive ? 'text-cyan-600 dark:text-cyan-400' : 'text-slate-400'}`} />
                  <span>{item.label}</span>
                </button>
              );
            })}
          </nav>

          {/* Right: Theme Toggle + Login / Signup matching Wireframe */}
          <div className="flex items-center gap-3 shrink-0">
            
            {/* Prominent Theme Toggle Button (Light <-> Dark) */}
            <button
              onClick={onToggleTheme}
              aria-label="Toggle Theme"
              className="flex items-center gap-2 px-3 py-1.5 rounded-xl bg-slate-100 dark:bg-slate-900 hover:bg-slate-200 dark:hover:bg-slate-800 border border-slate-300 dark:border-slate-700 text-xs font-semibold text-slate-700 dark:text-slate-200 transition-all shadow-sm active:scale-95 cursor-pointer"
              title={theme === 'dark' ? "Switch to Light Mode" : "Switch to Dark Mode"}
            >
              {theme === 'dark' ? (
                <>
                  <Sun className="w-4 h-4 text-amber-400 animate-spin-slow" />
                  <span className="hidden sm:inline">Light</span>
                </>
              ) : (
                <>
                  <Moon className="w-4 h-4 text-indigo-600" />
                  <span className="hidden sm:inline">Dark</span>
                </>
              )}
            </button>

            {/* Signup / Login Button matching Image 2 top left */}
            <button
              onClick={onOpenAuth}
              className="flex items-center gap-1.5 px-3.5 py-1.5 rounded-xl bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-bold shadow-md shadow-cyan-600/20 transition-all cursor-pointer"
            >
              <LogIn className="w-3.5 h-3.5" />
              <span>Login / Signup</span>
            </button>
          </div>
        </div>
      </div>
    </header>
  );
};
