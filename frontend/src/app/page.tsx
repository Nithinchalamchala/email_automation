"use client";

import { useState } from "react";
import { Sparkles, Mail, ShieldAlert, Cpu, ArrowRight, Activity } from "lucide-react";

export default function Home() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleConnectGmail = async (bypass = false) => {
    setLoading(true);
    setError(null);
    try {
      const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";
      
      if (bypass) {
        // Fast Developer Bypass Login
        const response = await fetch(`${apiUrl}/auth/bypass-login?email=nithin@lumiq.ai`, {
          method: "POST"
        });
        if (!response.ok) throw new Error("Bypass login failed");
        window.location.href = "/dashboard?email=nithin@lumiq.ai&bypass=true";
        return;
      }

      // Real OAuth login
      const response = await fetch(`${apiUrl}/auth/login`);
      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || "Google OAuth client configuration missing on backend.");
      }
      
      const data = await response.json();
      if (data.auth_url) {
        window.location.href = data.auth_url;
      } else {
        throw new Error("Invalid API response format");
      }
    } catch (err: any) {
      console.error(err);
      setError(err.message || "Failed to connect to backend server. Make sure FastAPI is running on port 8000.");
      setLoading(false);
    }
  };

  return (
    <div className="flex-1 flex flex-col items-center justify-between px-6 py-12 md:py-24 max-w-7xl mx-auto w-full relative z-10">
      {/* Navbar */}
      <header className="w-full flex items-center justify-between py-4 mb-16">
        <div className="flex items-center gap-2">
          <div className="h-10 w-10 rounded-xl bg-violet-600 flex items-center justify-center shadow-lg shadow-violet-500/30">
            <Cpu className="h-5 w-5 text-white" />
          </div>
          <span className="font-bold text-xl tracking-wider text-white">HERMES</span>
          <span className="text-[10px] bg-violet-500/20 text-violet-300 border border-violet-500/30 px-2 py-0.5 rounded-full uppercase font-medium">MVP</span>
        </div>
        <div className="flex items-center gap-4">
          <button 
            onClick={() => handleConnectGmail(true)}
            className="text-xs text-zinc-400 hover:text-white transition-colors cursor-pointer"
          >
            Demo Bypass Mode
          </button>
        </div>
      </header>

      {/* Main Hero */}
      <main className="flex-1 w-full flex flex-col lg:flex-row items-center gap-16 mb-20">
        <div className="flex-1 flex flex-col items-start gap-8 max-w-2xl text-left">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-violet-500/10 border border-violet-500/20 text-violet-300 text-xs font-medium">
            <Sparkles className="h-3 w-3 animate-pulse" />
            Linguistic-Aware AI Assistant
          </div>
          
          <h1 className="text-4xl sm:text-5xl lg:text-6xl font-extrabold tracking-tight text-white leading-[1.1]">
            AI That Drafts Emails in <span className="text-gradient">Your Authentic Voice</span>
          </h1>
          
          <p className="text-zinc-400 text-lg sm:text-xl leading-relaxed">
            HERMES syncs securely with Gmail, learns your specific writing templates, tone preferences, and greetings from historical sent emails, and prepares draft replies automatically. Safe, human-in-the-loop email automation.
          </p>

          {error && (
            <div className="w-full p-4 rounded-xl bg-red-500/10 border border-red-500/20 text-red-300 text-sm flex items-start gap-3">
              <ShieldAlert className="h-5 w-5 shrink-0 text-red-400 mt-0.5" />
              <span>{error}</span>
            </div>
          )}

          <div className="flex flex-col sm:flex-row gap-4 w-full sm:w-auto">
            <button
              onClick={() => handleConnectGmail(false)}
              disabled={loading}
              className="flex items-center justify-center gap-3 px-8 py-4 rounded-xl bg-violet-600 text-white font-semibold hover:bg-violet-500 active:scale-98 transition-all shadow-lg shadow-violet-500/20 disabled:opacity-50 cursor-pointer"
            >
              {loading ? (
                <div className="h-5 w-5 border-2 border-white border-t-transparent rounded-full animate-spin" />
              ) : (
                <Mail className="h-5 w-5" />
              )}
              Connect with Gmail OAuth
            </button>
            
            <button
              onClick={() => handleConnectGmail(true)}
              disabled={loading}
              className="flex items-center justify-center gap-2 px-8 py-4 rounded-xl bg-zinc-900 border border-zinc-800 text-zinc-300 font-semibold hover:bg-zinc-800 hover:text-white transition-all active:scale-98 cursor-pointer"
            >
              Explore Demo Sandbox
              <ArrowRight className="h-4 w-4" />
            </button>
          </div>
        </div>

        {/* Hero Visual Mockup */}
        <div className="flex-1 w-full lg:max-w-xl relative">
          <div className="glass-panel rounded-2xl p-6 relative overflow-hidden border border-white/10 shadow-2xl">
            {/* Background Blur */}
            <div className="absolute top-0 right-0 w-24 h-24 bg-violet-500/20 rounded-full blur-xl pointer-events-none" />
            
            {/* Mock Dashboard Card */}
            <div className="flex items-center justify-between border-b border-white/5 pb-4 mb-4">
              <div className="flex items-center gap-3">
                <div className="h-3 w-3 rounded-full bg-red-500" />
                <div className="h-3 w-3 rounded-full bg-yellow-500" />
                <div className="h-3 w-3 rounded-full bg-green-500" />
              </div>
              <span className="text-xs text-zinc-500 font-mono">hermes_dashboard_v1.pkg</span>
            </div>

            <div className="space-y-4">
              {/* Profile Card Mock */}
              <div className="p-4 rounded-xl bg-white/5 border border-white/5 space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-xs text-zinc-400 font-medium">Communication Profile</span>
                  <span className="text-[10px] bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 px-2 py-0.5 rounded">Learned</span>
                </div>
                <div className="h-2 w-full bg-zinc-800 rounded-full overflow-hidden">
                  <div className="h-full bg-violet-500 w-[85%]" />
                </div>
                <div className="flex items-center justify-between text-[10px] text-zinc-500">
                  <span>Tone: Professional-Casual</span>
                  <span>Formality Score: 40%</span>
                </div>
              </div>

              {/* Dynamic Draft Mock */}
              <div className="p-4 rounded-xl bg-white/5 border border-violet-500/20 space-y-3">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <div className="h-2 w-2 rounded-full bg-violet-500 animate-pulse" />
                    <span className="text-xs font-semibold text-white">Draft Generation Engine</span>
                  </div>
                  <span className="text-xs text-violet-400 font-bold">85% Match</span>
                </div>
                <div className="space-y-1.5 text-xs font-mono text-zinc-400">
                  <p className="text-zinc-500">&gt; Incoming: "Can we schedule a time tomorrow to review?"</p>
                  <p className="text-violet-300 font-semibold">&gt; Drafted Reply:</p>
                  <p className="italic text-zinc-300 pl-2 border-l border-violet-500/30">"Hey John, sounds good! Happy to jump on a quick call tomorrow afternoon. Let me know what time works best for you. Best,"</p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="w-full flex flex-col md:flex-row items-center justify-between py-6 border-t border-white/5 text-xs text-zinc-500 gap-4">
        <p>&copy; 2026 HERMES Agent Systems. All rights reserved.</p>
        <div className="flex gap-6">
          <span className="hover:text-zinc-400 transition-colors">Privacy Policy</span>
          <span className="hover:text-zinc-400 transition-colors">Terms of Service</span>
          <span className="hover:text-zinc-400 transition-colors flex items-center gap-1.5">
            <Activity className="h-3 w-3 text-emerald-500" />
            System Status: Nominal
          </span>
        </div>
      </footer>
    </div>
  );
}
