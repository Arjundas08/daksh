import React, { Suspense, lazy, useEffect, useState } from 'react';
import { Navigate, Route, Routes, useNavigate } from 'react-router-dom';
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

  if (loading) {
    return (
      <div className="min-h-screen bg-hero flex items-center justify-center">
        <PageLoader />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-hero flex flex-col relative overflow-hidden">
      <Particles />

      {/* Header */}
      <header
        className={`backdrop-blur-2xl bg-white/5 border-b border-white/10 px-6 py-4 flex items-center justify-between sticky top-0 z-50 transition-all duration-700 ${
          isLoaded ? 'animate-header' : 'opacity-0'
        }`}
      >
        <button
          type="button"
          onClick={() => navigate('/')}
          className="flex items-center gap-4 cursor-pointer group text-left"
        >
          <div className="relative">
            <div className="w-12 h-12 rounded-2xl bg-gradient-to-br from-orange-400 via-orange-500 to-orange-600 flex items-center justify-center shadow-lg shadow-orange-500/30 group-hover:shadow-orange-500/50 transition-all duration-300 animate-glow">
              <span className="text-white font-black text-2xl tracking-tighter" style={{ fontFamily: 'Outfit' }}>
                D
              </span>
            </div>
            <div className="absolute inset-0 rounded-2xl border-2 border-orange-400 animate-ping opacity-20" />
          </div>
          <div>
            <h1
              className="text-2xl font-black text-white leading-none tracking-tight flex items-center gap-2"
              style={{ fontFamily: 'Outfit' }}
            >
              DAKSH
              <span className="text-[10px] bg-gradient-to-r from-orange-400 to-orange-500 text-white px-2 py-0.5 rounded-full font-bold tracking-wider uppercase">
                2.0
              </span>
            </h1>
            <span className="text-[11px] text-white/40 font-semibold tracking-[0.25em] uppercase">
              Digital Shram Protocol
            </span>
          </div>
        </button>

        <div className="flex bg-white/5 backdrop-blur-xl rounded-2xl p-1 gap-1 border border-white/10">
          {Object.entries(langLabels).map(([code, label]) => (
            <button
              key={code}
              onClick={() => changeLanguage(code)}
              className={`px-4 py-2 rounded-xl text-sm font-bold transition-all duration-300 ${
                language === code
                  ? 'bg-gradient-to-r from-orange-500 to-orange-600 text-white shadow-lg shadow-orange-500/30'
                  : 'text-white/50 hover:text-white hover:bg-white/5'
              }`}
            >
              {label}
            </button>
          ))}
        </div>
      </header>

      {/* Main Routed Content */}
      <main className="flex-1 flex items-center justify-center px-6 py-8 z-10 relative">
        <Suspense fallback={<PageLoader />}>
          <Routes>
            <Route
              path="/"
              element={
                user && role === 'worker' ? (
                  <Navigate to="/worker/dashboard" replace />
                ) : user && role === 'contractor' ? (
                  <Navigate to="/contractor/dashboard" replace />
                ) : (
                  <div className="w-full max-w-6xl space-y-12">
                    <div className={`flex justify-center ${isLoaded ? 'animate-in-delay-1' : 'opacity-0'}`}>
                      <div className="inline-flex items-center gap-2.5 px-5 py-2.5 rounded-full bg-white/5 backdrop-blur-md border border-white/10 text-white/80 text-sm font-semibold shadow-xl">
                        <span className="relative flex h-2.5 w-2.5">
                          <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75" />
                          <span className="relative inline-flex rounded-full h-2.5 w-2.5 bg-green-400" />
                        </span>
                        {text.badge}
                      </div>
                    </div>

                    <div className={`text-center space-y-6 ${isLoaded ? 'animate-in-delay-2' : 'opacity-0'}`}>
                      <h2
                        className="text-6xl md:text-8xl lg:text-[100px] font-black leading-[1.05] tracking-tight"
                        style={{ fontFamily: 'Outfit' }}
                      >
                        <span className="text-white">{text.tagline}</span>
                        <br />
                        <span className="gradient-text">{text.tagline2}</span>
                      </h2>
                      <p className="text-xl md:text-3xl text-white/60 font-medium max-w-3xl mx-auto leading-relaxed">
                        {text.subtitle}
                      </p>
                    </div>

                    <div className={`flex flex-wrap items-center justify-center gap-4 py-4 ${isLoaded ? 'animate-in-delay-3' : 'opacity-0'}`}>
                      {[text.feat1, text.feat2, text.feat3, text.feat4].map((feat, i) => (
                        <span
                          key={i}
                          className="px-6 py-3 rounded-full bg-white/5 border border-white/10 text-white/70 text-base md:text-lg font-semibold backdrop-blur-sm hover:bg-white/10 hover:border-white/20 transition-all cursor-default shadow-lg"
                        >
                          {feat}
                        </span>
                      ))}
                    </div>

                    <div className={`grid md:grid-cols-2 gap-8 max-w-4xl mx-auto ${isLoaded ? 'animate-in-delay-4' : 'opacity-0'}`}>
                      <button
                        onClick={() => navigate('/worker/auth')}
                        className="card-glass text-left p-0 cursor-pointer group active:scale-[0.97] transition-all overflow-hidden hover:shadow-[0_0_40px_rgba(249,115,22,0.3)]"
                      >
                        <div className="relative h-64 overflow-hidden">
                          <img
                            src="/worker.png"
                            alt="Worker"
                            className="w-full h-full object-cover group-hover:scale-110 transition-transform duration-700"
                          />
                          <div className="absolute inset-0 bg-gradient-to-t from-black/90 via-black/30 to-transparent" />
                          <div className="absolute bottom-5 left-6 right-6">
                            <h3 className="text-3xl font-black text-white leading-tight">{text.worker}</h3>
                          </div>
                        </div>
                        <div className="p-6 space-y-4">
                          <p className="text-base text-white/60 leading-relaxed line-clamp-2">{text.workerSub}</p>
                          <div className="inline-flex items-center gap-2 text-sm font-bold text-orange-400 bg-orange-400/10 px-4 py-2 rounded-full border border-orange-400/20">
                            {text.workerTag}
                          </div>
                        </div>
                      </button>

                      <button
                        onClick={() => navigate('/contractor/auth')}
                        className="card-glass text-left p-0 cursor-pointer group active:scale-[0.97] transition-all overflow-hidden hover:shadow-[0_0_40px_rgba(59,130,246,0.3)]"
                      >
                        <div className="relative h-64 overflow-hidden">
                          <img
                            src="/contractor.png"
                            alt="Contractor"
                            className="w-full h-full object-cover group-hover:scale-110 transition-transform duration-700"
                          />
                          <div className="absolute inset-0 bg-gradient-to-t from-black/90 via-black/30 to-transparent" />
                          <div className="absolute bottom-5 left-6 right-6">
                            <h3 className="text-3xl font-black text-white leading-tight">{text.contractor}</h3>
                          </div>
                        </div>
                        <div className="p-6 space-y-4">
                          <p className="text-base text-white/60 leading-relaxed line-clamp-2">{text.contractorSub}</p>
                          <div className="inline-flex items-center gap-2 text-sm font-bold text-blue-400 bg-blue-400/10 px-4 py-2 rounded-full border border-blue-400/20">
                            {text.contractorTag}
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
