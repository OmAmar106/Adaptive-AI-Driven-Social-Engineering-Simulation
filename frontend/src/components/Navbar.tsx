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
    <header className="sticky top-0 z-50 bg-[#fbfbf9]/90 dark:bg-[#121317]/90 backdrop-blur-md border-b border-[#ded9cc] dark:border-white/[0.08]">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-14 gap-4">
          
          {/* Left: Brand Identity (Crisp, engineering-led) */}
          <div 
            onClick={() => onSelectView('home')}
            className="flex items-center gap-3 cursor-pointer group shrink-0 active:scale-[0.98] transition-all duration-200 ease-out"
          >
            <div className="flex items-center justify-center w-8 h-8 rounded-sm bg-[#16171b] dark:bg-[#1a1c22] border border-[#ded9cc] dark:border-white/[0.12] text-petrol-600 dark:text-petrol-400 group-hover:border-petrol-600 transition-colors">
              <ShieldAlert className="w-4 h-4" />
            </div>
            <div>
              <div className="font-bold text-sm tracking-tight text-[#18191c] dark:text-[#edebe6] flex items-center gap-2">
                <span>AegisPhish</span>
                <span className="text-[10px] font-mono px-1.5 py-0.2 bg-[#edebe4] dark:bg-white/[0.06] text-[#6b675e] dark:text-[#9ea3b0] border border-[#ded9cc] dark:border-white/[0.06] rounded-sm uppercase tracking-wider">
                  AI Defense
                </span>
              </div>
            </div>
          </div>

          {/* Center: Clean Asymmetric Navigation Strip */}
          <nav className="hidden md:flex items-center gap-1 bg-[#edebe4]/70 dark:bg-[#17181d] p-1 rounded-md border border-[#ded9cc] dark:border-white/[0.06]">
            {[
              { id: 'home', label: 'Console', icon: Home },
              { id: 'past-requests', label: 'Past Requests', icon: FileText },
              { id: 'new-request', label: 'New Assessment', icon: PlusCircle },
              { id: 'ai-chatbot', label: 'AI Analyst', icon: MessageSquare },
              { id: 'protection', label: 'Defense Protocols', icon: ShieldCheck },
            ].map((item) => {
              const Icon = item.icon;
              const isActive = currentView === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => onSelectView(item.id)}
                  className={`flex items-center gap-1.5 px-3 py-1 rounded-sm text-xs font-medium active:scale-[0.98] transition-all duration-200 ease-out cursor-pointer ${
                    isActive
                      ? 'bg-[#ffffff] dark:bg-[#22242c] text-[#18191c] dark:text-[#edebe6] shadow-micro border border-[#ded9cc] dark:border-white/[0.12]'
                      : 'text-[#636773] dark:text-[#8f94a3] hover:text-[#18191c] dark:hover:text-[#edebe6] hover:bg-[#ded9cc]/40 dark:hover:bg-white/[0.04]'
                  }`}
                >
                  <Icon className={`w-3.5 h-3.5 ${isActive ? 'text-petrol-600 dark:text-petrol-400' : 'opacity-70'}`} />
                  <span>{item.label}</span>
                </button>
              );
            })}
          </nav>

          {/* Right: Tactile Theme Toggle + Auth Button */}
          <div className="flex items-center gap-2.5 shrink-0">
            
            {/* Theme Toggle Button */}
            <button
              onClick={onToggleTheme}
              aria-label="Toggle Theme"
              className="flex items-center gap-1.5 px-2.5 py-1.5 rounded-sm bg-[#ffffff] dark:bg-[#18191e] hover:bg-[#edebe4] dark:hover:bg-[#20232b] border border-[#ded9cc] dark:border-white/[0.1] text-xs font-mono text-[#4b4e57] dark:text-[#a5abb8] active:scale-[0.98] transition-all duration-200 ease-out cursor-pointer"
              title={theme === 'dark' ? "Switch to Light Theme" : "Switch to Dark Theme"}
            >
              {theme === 'dark' ? (
                <>
                  <Sun className="w-3.5 h-3.5 text-amberwarm-500" />
                  <span className="hidden sm:inline text-[11px]">Light</span>
                </>
              ) : (
                <>
                  <Moon className="w-3.5 h-3.5 text-petrol-700" />
                  <span className="hidden sm:inline text-[11px]">Dark</span>
                </>
              )}
            </button>

            {/* Login / Signup Button */}
            <button
              onClick={onOpenAuth}
              className="flex items-center gap-1.5 px-3 py-1.5 rounded-sm bg-[#18191c] dark:bg-[#242731] hover:bg-[#2d3039] dark:hover:bg-[#2e323e] text-[#fbfbf9] dark:text-[#edebe6] text-xs font-medium border border-[#383b45] dark:border-white/[0.14] active:scale-[0.98] transition-all duration-200 ease-out cursor-pointer shadow-micro"
            >
              <LogIn className="w-3.5 h-3.5 text-petrol-400" />
              <span>Portal Auth</span>
            </button>
          </div>
        </div>
      </div>
    </header>
  );
};
