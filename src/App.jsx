import React, { Suspense, lazy, useEffect, useState } from 'react';
import { Navigate, Route, Routes, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from './context/AuthContext';
import { useToast } from './context/ToastContext';
import { apiJson } from './utils/api';
import WorkerAuth from './components/WorkerAuth';
import WorkerHome from './components/WorkerHome';
import ContractorAuth from './components/ContractorAuth';
import AgentCommandCenter from './components/AgentCommandCenter';

const WorkerDashboard = lazy(() => import('./components/WorkerDashboard'));
const ContractorDashboard = lazy(() => import('./components/ContractorDashboard'));
const VerifyWorker = lazy(() => import('./components/VerifyWorker'));

const PARTICLE_SEEDS = Array.from({ length: 12 }, (_, i) => ({
  id: i,
  left: `${(i * 8.3 + 4) % 98}%`,
  duration: `${9 + (i % 5) * 2.5}s`,
  delay: `${(i % 4) * 1.2}s`,
  size: `${2 + (i % 4)}px`,
  opacity: 0.25 + (i % 4) * 0.12,
}));

function Particles() {
  return (
    <div className="fixed inset-0 pointer-events-none z-0 overflow-hidden" aria-hidden="true">
      {PARTICLE_SEEDS.map((p) => (
        <div
          key={p.id}
          className="particle"
          style={{
            left: p.left,
            animationDuration: p.duration,
            animationDelay: p.delay,
            width: p.size,
            height: p.size,
            opacity: p.opacity,
          }}
        />
      ))}
    </div>
  );
}

function PageLoader() {
  return (
    <div className="min-h-[60vh] flex items-center justify-center">
      <div className="w-10 h-10 border-4 border-orange-500 border-t-transparent rounded-full animate-spin" />
    </div>
  );
}

const HERO_TRANSLATIONS = {
  hi: {
    tagline: 'हुनर को सम्मान।',
    tagline2: 'काम को ज़िम्मेदारी।',
    subtitle: 'बोलो, बनाओ, कमाओ — सब कुछ अपने फ़ोन से',
    badge: 'Voice-First Platform',
    feat1: '🎙️ Voice AI',
    feat2: '🛡️ Verified ID',
    feat3: '⚡ Instant Match',
    feat4: '🌐 Multilingual',
    worker: 'मैं मज़दूर हूँ',
    workerSub: 'बोलकर अपना Digital ID बनाओ — काम तुम्हें ढूंढेगा',
    workerTag: '🎙️ 30 सेकंड में रजिस्टर',
    contractor: 'मैं ठेकेदार हूँ',
    contractorSub: 'AI से सबसे सही कारीगर पाओ — Verified, Trusted',
    contractorTag: '⚡ Smart Matching',
  },
  te: {
    tagline: 'నైపుణ్యానికి గౌరవం.',
    tagline2: 'పనికి బాధ్యత.',
    subtitle: 'మాట్లాడండి, నిర్మించండి, సంపాదించండి — మీ ఫోన్ నుండి',
    badge: 'Voice-First Platform',
    feat1: '🎙️ Voice AI',
    feat2: '🛡️ Verified ID',
    feat3: '⚡ Instant Match',
    feat4: '🌐 Multilingual',
    worker: 'నేను కూలీని',
    workerSub: 'మాట్లాడి మీ Digital ID సృష్టించండి — పని మిమ్మల్ని కనుగొంటుంది',
    workerTag: '🎙️ 30 సెకన్లలో రిజిస్టర్',
    contractor: 'నేను కాంట్రాక్టర్‌ని',
    contractorSub: 'AI తో సరైన పనివారిని పొందండి — Verified, Trusted',
    contractorTag: '⚡ Smart Matching',
  },
  en: {
    tagline: 'Skills Deserve',
    tagline2: 'Respect.',
    subtitle: 'Speak. Build. Earn — everything from your phone',
    badge: 'Voice-First Platform',
    feat1: '🎙️ Voice AI',
    feat2: '🛡️ Verified ID',
    feat3: '⚡ Instant Match',
    feat4: '🌐 Multilingual',
    worker: 'I am a Worker',
    workerSub: 'Create your Digital ID by voice — jobs will find you',
    workerTag: '🎙️ Register in 30 sec',
    contractor: 'I am a Contractor',
    contractorSub: 'Find the right skilled workers with AI — Verified & Trusted',
    contractorTag: '⚡ Smart Matching',
  },
};

export default function App() {
  const navigate = useNavigate();
  const location = useLocation();
  const { user, role, loading, saveSession, logout } = useAuth();
  const toast = useToast();

  const [language, setLanguage] = useState(() => localStorage.getItem('lang') || 'hi');
  const [isLoaded, setIsLoaded] = useState(false);
  const [authData, setAuthData] = useState(null);
  const [showCommandCenter, setShowCommandCenter] = useState(false);

  useEffect(() => {
    const id = setTimeout(() => setIsLoaded(true), 60);
    return () => clearTimeout(id);
  }, []);

  const changeLanguage = (code) => {
    setLanguage(code);
    localStorage.setItem('lang', code);
  };

  const handleLogout = () => {
    logout();
    setAuthData(null);
    navigate('/');
  };

  const handleWorkerAuth = async (data) => {
    const { mode, phone, password, google_uid, email, name, photo } = data;
    setAuthData(data);

    try {
      if (mode === 'google') {
        const res = await apiJson('/api/auth/google', {
          method: 'POST',
          body: JSON.stringify({
            google_uid,
            email,
            name,
            photo,
            role: 'worker',
          }),
        });
        saveSession(res.worker, 'worker', res.tokens);
        toast.success(`Welcome, ${res.worker.name}!`);
        navigate('/worker/dashboard');
        return;
      }

      if (mode === 'login') {
        const res = await apiJson('/api/workers/login', {
          method: 'POST',
          body: JSON.stringify({ phone, password }),
        });
        saveSession(res.worker, 'worker', res.tokens);
        toast.success(`Welcome back, ${res.worker.name}!`);
        navigate('/worker/dashboard');
      } else if (mode === 'register') {
        const check = await apiJson('/api/workers/check-phone', {
          method: 'POST',
          body: JSON.stringify({ phone }),
        });
        if (check.exists) {
          toast.error('Account already exists! Please login.');
          return;
        }
        navigate('/worker/register');
      }
    } catch (err) {
      toast.error(err.message || 'Authentication failed');
    }
  };

  const handleContractorAuth = async (data) => {
    const { mode, phone, password, name, companyName, email, google_uid, photo } = data;
    try {
      if (mode === 'google') {
        const res = await apiJson('/api/auth/google', {
          method: 'POST',
          body: JSON.stringify({
            google_uid,
            email,
            name,
            photo,
            role: 'contractor',
          }),
        });
        saveSession(res.contractor, 'contractor', res.tokens);
        toast.success(`Welcome, ${res.contractor.name}!`);
        navigate('/contractor/dashboard');
        return;
      }

      if (mode === 'login') {
        const res = await apiJson('/api/contractors/login', {
          method: 'POST',
          body: JSON.stringify({ phone, password }),
        });
        saveSession(res.contractor, 'contractor', res.tokens);
        toast.success(`Welcome back, ${res.contractor.name}!`);
        navigate('/contractor/dashboard');
      } else if (mode === 'register') {
        const res = await apiJson('/api/contractors/register', {
          method: 'POST',
          body: JSON.stringify({
            phone,
            password,
            name,
            company_name: companyName || name,
            email: email || '',
            photo: photo || '',
          }),
        });
        saveSession(res.contractor, 'contractor', res.tokens);
        toast.success('Contractor account created!');
        navigate('/contractor/dashboard');
      }
    } catch (err) {
      toast.error(err.message || 'Contractor authentication failed');
    }
  };

  const langLabels = { hi: 'हिंदी', te: 'తెలుగు', en: 'English' };
  const text = HERO_TRANSLATIONS[language] || HERO_TRANSLATIONS.en;
  const isDashboard =
    location.pathname.startsWith('/worker/dashboard') ||
    location.pathname.startsWith('/contractor/dashboard');

  if (loading) {
    return (
      <div className="min-h-screen bg-hero flex items-center justify-center">
        <PageLoader />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-hero flex flex-col relative overflow-x-clip">
      {!isDashboard && <Particles />}

      {/* Header (hidden on full-screen dashboards which have their own sidebar/nav) */}
      {!isDashboard && (
        <header
          className={`backdrop-blur-2xl bg-slate-950/60 border-b border-white/10 px-4 sm:px-6 py-3 sm:py-3.5 flex items-center justify-between sticky top-0 z-50 transition-all duration-300 ${
            isLoaded ? 'animate-header' : 'opacity-0'
          }`}
        >
        <button
          type="button"
          onClick={() => navigate('/')}
          className="flex items-center gap-3 sm:gap-4 cursor-pointer group text-left"
        >
          <div className="relative">
            <div className="w-10 h-10 sm:w-12 sm:h-12 rounded-2xl bg-gradient-to-br from-orange-400 via-orange-500 to-orange-600 flex items-center justify-center shadow-lg shadow-orange-500/30 group-hover:shadow-orange-500/50 group-hover:scale-105 transition-all duration-300 animate-glow">
              <span className="font-display text-white font-black text-xl sm:text-2xl tracking-tighter">
                D
              </span>
            </div>
            <div className="absolute inset-0 rounded-2xl border-2 border-orange-400 animate-ping opacity-20" />
          </div>
          <div>
            <h1 className="font-display text-xl sm:text-2xl font-black text-white leading-none tracking-tight flex items-center gap-2">
              DAKSH
              <span className="text-[10px] bg-gradient-to-r from-orange-400 to-orange-500 text-white px-2 py-0.5 rounded-full font-bold tracking-wider uppercase shadow-sm">
                2.0
              </span>
            </h1>
            <span className="hidden sm:inline-block text-[11px] text-white/45 font-semibold tracking-[0.22em] uppercase">
              Digital Shram Protocol
            </span>
          </div>
        </button>

        <div className="flex bg-white/5 backdrop-blur-xl rounded-2xl p-1 gap-1 border border-white/10">
          {Object.entries(langLabels).map(([code, label]) => (
            <button
              key={code}
              onClick={() => changeLanguage(code)}
              className={`px-2.5 sm:px-4 py-1.5 sm:py-2 rounded-xl text-xs sm:text-sm font-bold transition-all duration-300 ${
                language === code
                  ? 'bg-gradient-to-r from-orange-500 to-orange-600 text-white shadow-lg shadow-orange-500/30 scale-[1.02]'
                  : 'text-white/55 hover:text-white hover:bg-white/5'
              }`}
            >
              {label}
            </button>
          ))}
        </div>
        </header>
      )}

      {/* Main Routed Content */}
      <main
        className={
          isDashboard
            ? 'flex-1 w-full z-10 relative'
            : 'flex-1 flex items-center justify-center px-4 sm:px-6 py-4 sm:py-5 z-10 relative'
        }
      >
        <div key={location.pathname} className="w-full flex justify-center page-enter">
          <Suspense fallback={<PageLoader />}>
            <Routes location={location}>
            <Route
              path="/"
              element={
                user && role === 'worker' ? (
                  <Navigate to="/worker/dashboard" replace />
                ) : user && role === 'contractor' ? (
                  <Navigate to="/contractor/dashboard" replace />
                ) : (
                  <div className="w-full max-w-5xl space-y-4 sm:space-y-5 relative">
                    {/* Ambient Hero Glow */}
                    <div
                      className="pointer-events-none absolute -top-16 left-1/2 -translate-x-1/2 w-[520px] h-[220px] rounded-full bg-orange-500/15 blur-[110px]"
                      aria-hidden="true"
                    />

                    <div className={`flex justify-center ${isLoaded ? 'animate-in-delay-1' : 'opacity-0'}`}>
                      <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-white/5 backdrop-blur-md border border-white/15 text-white/85 text-xs font-semibold shadow-lg">
                        <span className="relative flex h-2 w-2">
                          <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75" />
                          <span className="relative inline-flex rounded-full h-2 w-2 bg-green-400" />
                        </span>
                        {text.badge}
                      </div>
                    </div>

                    <div className={`text-center space-y-3 sm:space-y-4 ${isLoaded ? 'animate-in-delay-2' : 'opacity-0'}`}>
                      <h2 className="font-display text-4xl sm:text-6xl lg:text-7xl font-black leading-[1.08] tracking-tight">
                        <span className="text-white">{text.tagline}</span>{' '}
                        <br className="hidden sm:block" />
                        <span className="gradient-text">{text.tagline2}</span>
                      </h2>
                      <p className="text-base sm:text-xl text-white/65 font-medium max-w-2xl mx-auto leading-relaxed">
                        {text.subtitle}
                      </p>
                    </div>

                    <div className={`flex flex-wrap items-center justify-center gap-2 sm:gap-3 ${isLoaded ? 'animate-in-delay-3' : 'opacity-0'}`}>
                      {[text.feat1, text.feat2, text.feat3, text.feat4].map((feat, i) => (
                        <span
                          key={i}
                          className="px-3.5 py-1.5 rounded-full bg-white/5 border border-white/10 text-white/70 text-xs sm:text-sm font-medium backdrop-blur-sm cursor-default"
                        >
                          {feat}
                        </span>
                      ))}
                    </div>

                    <div className={`grid md:grid-cols-2 gap-5 sm:gap-7 max-w-4xl mx-auto pt-1 items-stretch ${isLoaded ? 'animate-in-delay-4' : 'opacity-0'}`}>
                      <button
                        onClick={() => navigate('/worker/auth')}
                        className="card-glass flex flex-col text-left p-0 cursor-pointer group active:scale-[0.98] transition-all overflow-hidden hover:shadow-[0_0_45px_rgba(249,115,22,0.3)]"
                      >
                        <div className="relative w-full h-36 sm:h-40 overflow-hidden shrink-0">
                          <img
                            src="/worker.png"
                            alt="Worker"
                            className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-700 ease-out"
                          />
                          <div className="absolute inset-0 bg-gradient-to-t from-slate-950/95 via-slate-950/35 to-transparent" />
                          <div className="absolute bottom-4 left-5 right-5 flex items-end justify-between">
                            <h3 className="font-display text-2xl sm:text-3xl font-black text-white leading-tight">{text.worker}</h3>
                            <span className="w-9 h-9 rounded-full bg-white/10 backdrop-blur-md border border-white/20 flex items-center justify-center text-white text-lg group-hover:translate-x-1 group-hover:bg-orange-500 group-hover:border-orange-400 transition-all duration-300">
                              →
                            </span>
                          </div>
                        </div>
                        <div className="p-5 sm:p-6 flex flex-col justify-between flex-1 gap-4 w-full">
                          <p className="text-sm sm:text-base text-white/65 leading-relaxed line-clamp-2">{text.workerSub}</p>
                          <div>
                            <span className="inline-flex items-center gap-2 text-xs sm:text-sm font-bold text-orange-400 bg-orange-400/10 px-4 py-1.5 rounded-full border border-orange-400/20">
                              {text.workerTag}
                            </span>
                          </div>
                        </div>
                      </button>

                      <button
                        onClick={() => navigate('/contractor/auth')}
                        className="card-glass flex flex-col text-left p-0 cursor-pointer group active:scale-[0.98] transition-all overflow-hidden hover:shadow-[0_0_45px_rgba(59,130,246,0.3)]"
                      >
                        <div className="relative w-full h-36 sm:h-40 overflow-hidden shrink-0">
                          <img
                            src="/contractor.png"
                            alt="Contractor"
                            className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-700 ease-out"
                          />
                          <div className="absolute inset-0 bg-gradient-to-t from-slate-950/95 via-slate-950/35 to-transparent" />
                          <div className="absolute bottom-4 left-5 right-5 flex items-end justify-between">
                            <h3 className="font-display text-2xl sm:text-3xl font-black text-white leading-tight">{text.contractor}</h3>
                            <span className="w-9 h-9 rounded-full bg-white/10 backdrop-blur-md border border-white/20 flex items-center justify-center text-white text-lg group-hover:translate-x-1 group-hover:bg-blue-500 group-hover:border-blue-400 transition-all duration-300">
                              →
                            </span>
                          </div>
                        </div>
                        <div className="p-5 sm:p-6 flex flex-col justify-between flex-1 gap-4 w-full">
                          <p className="text-sm sm:text-base text-white/65 leading-relaxed line-clamp-2">{text.contractorSub}</p>
                          <div>
                            <span className="inline-flex items-center gap-2 text-xs sm:text-sm font-bold text-blue-400 bg-blue-400/10 px-4 py-1.5 rounded-full border border-blue-400/20">
                              {text.contractorTag}
                            </span>
                          </div>
                        </div>
                      </button>
                    </div>
                  </div>
                )
              }
            />

            <Route
              path="/worker/auth"
              element={
                <WorkerAuth
                  language={language}
                  onAuthSuccess={handleWorkerAuth}
                  onBack={() => navigate('/')}
                />
              }
            />
            <Route
              path="/worker/register"
              element={
                <WorkerHome
                  language={language}
                  authData={authData}
                  onBack={() => navigate('/worker/auth')}
                  onComplete={(newWorker, tokens) => {
                    saveSession(newWorker, 'worker', tokens);
                    navigate('/worker/dashboard');
                  }}
                />
              }
            />
            <Route
              path="/worker/dashboard"
              element={
                user && role === 'worker' ? (
                  <WorkerDashboard
                    worker={user}
                    language={language}
                    setLanguage={changeLanguage}
                    onLogout={handleLogout}
                  />
                ) : (
                  <Navigate to="/worker/auth" replace />
                )
              }
            />

            <Route
              path="/contractor/auth"
              element={
                <ContractorAuth
                  language={language}
                  onAuthSuccess={handleContractorAuth}
                  onBack={() => navigate('/')}
                />
              }
            />
            <Route
              path="/contractor/dashboard"
              element={
                user && role === 'contractor' ? (
                  <ContractorDashboard
                    contractor={user}
                    language={language}
                    setLanguage={changeLanguage}
                    onLogout={handleLogout}
                  />
                ) : (
                  <Navigate to="/contractor/auth" replace />
                )
              }
            />

            <Route path="/verify/:workerId" element={<VerifyWorker />} />
            <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
          </Suspense>
        </div>
      </main>

      {user && (
        <button
          onClick={() => setShowCommandCenter((prev) => !prev)}
          className="fixed bottom-6 left-6 z-50 w-14 h-14 rounded-2xl bg-gradient-to-br from-emerald-500 to-cyan-500 flex items-center justify-center shadow-xl shadow-emerald-500/40 hover:shadow-emerald-500/60 hover:scale-110 transition-all active:scale-95 group"
          title="Agent Command Center"
          aria-label="Open Agent Command Center"
        >
          <span className="text-2xl group-hover:animate-bounce">🤖</span>
          <span className="absolute -top-1 -right-1 w-3.5 h-3.5 rounded-full bg-green-400 border-2 border-[#0c0a1a] animate-pulse" />
        </button>
      )}

      {showCommandCenter && (
        <AgentCommandCenter onClose={() => setShowCommandCenter(false)} />
      )}
    </div>
  );
}
