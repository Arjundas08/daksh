import React, { useState } from 'react';
import { signInWithPopup } from 'firebase/auth';
import { auth, googleProvider, isFirebaseConfigured } from '../firebase';

export default function ContractorAuth({ language, onAuthSuccess, onBack }) {
  const [mode, setMode] = useState(null); // 'login' | 'register'
  const [step, setStep] = useState('input');
  
  // Form fields
  const [phone, setPhone] = useState('');
  const [password, setPassword] = useState('');
  const [name, setName] = useState('');
  const [companyName, setCompanyName] = useState('');
  const [email, setEmail] = useState('');
  const [photo, setPhoto] = useState('');
  
  const [error, setError] = useState('');

  const text = language === 'hi' ? {
    loginTitle: 'ठेकेदार लॉगिन',
    registerTitle: 'नया ठेकेदार अकाउंट',
    phoneSub: 'अपने अकाउंट में लॉगिन करें',
    regSub: 'अपना विवरण दर्ज करें',
    phonePh: '10 अंकों का नंबर',
    passPh: 'अपना पासवर्ड डालें',
    namePh: 'आपका नाम',
    companyPh: 'कंपनी का नाम',
    emailPh: 'ईमेल (वैकल्पिक)',
    loginBtn: 'लॉगिन करें',
    regBtn: 'रजिस्टर करें',
    processing: 'कृपया प्रतीक्षा करें...',
  } : {
    loginTitle: 'Contractor Login',
    registerTitle: 'Register Contractor',
    phoneSub: 'Access your enterprise dashboard',
    regSub: 'Enter your business details below',
    phonePh: '10-digit mobile number',
    passPh: 'Enter Password',
    namePh: 'Your Full Name',
    companyPh: 'Company Name',
    emailPh: 'Business Email',
    loginBtn: 'Login to Dashboard',
    regBtn: 'Create Account',
    processing: 'Authenticating...',
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (phone.length < 10 || password.length < 6) {
      setError('Please enter valid phone (10 digits) and password (min 6 chars).');
      return;
    }
    if (mode === 'register' && (!name || !companyName)) {
      setError('Name and Company Name are required.');
      return;
    }
    
    setError('');
    setStep('loading');

    setTimeout(() => {
      onAuthSuccess({
        mode,
        phone,
        password,
        name,
        companyName,
        email,
        photo,
      });
    }, 1000);
  };

  const handlePhotoUpload = (e) => {
    const file = e.target.files[0];
    if (file) {
      const reader = new FileReader();
      reader.onloadend = () => {
        setPhoto(reader.result);
      };
      reader.readAsDataURL(file);
    }
  };

  return (
    <div className="w-full max-w-5xl mx-auto py-2 sm:py-6 animate-in">
      <div className="grid md:grid-cols-2 gap-8 lg:gap-14 items-center">
        <div className="hidden md:flex flex-col justify-center space-y-5">
          <div className="w-14 h-14 rounded-2xl bg-gradient-to-br from-blue-500 to-blue-700 flex items-center justify-center shadow-2xl shadow-blue-500/40">
            <span className="font-display text-white font-black text-2xl">D</span>
          </div>
          <h1 className="font-display text-5xl lg:text-7xl font-black text-white leading-[1.08] tracking-tight">
            Scale Your <br />
            <span className="gradient-text-blue">Workforce.</span>
          </h1>
          <p className="text-lg text-white/65 font-medium max-w-md leading-relaxed">
            Hire verified workers instantly. Manage contracts, payments, and safety tracking on the DAKSH Enterprise network.
          </p>
        </div>

        <div className="w-full max-w-md mx-auto md:ml-auto md:mr-0">
          <div className="md:hidden text-center mb-6 space-y-1.5">
            <h1 className="font-display text-3xl font-black text-white">Enterprise Access</h1>
            <p className="text-blue-200/60 text-sm">Contractor Portal</p>
          </div>

          <div className="card-glass p-6 sm:p-8 lg:p-10 border border-blue-500/25 bg-slate-950/60 backdrop-blur-2xl shadow-[0_20px_60px_rgba(37,99,235,0.2)] rounded-[2rem]">
            {!mode && (
              <div className="space-y-6 text-center animate-in">
                <div className="space-y-1.5">
                  <h2 className="font-display text-3xl font-black text-white">Enterprise Access</h2>
                  <p className="text-blue-200/55 font-medium text-sm">Contractor Portal</p>
                </div>

                <div className="space-y-3.5 pt-2">
                  <button
                    onClick={() => setMode('login')}
                    className="w-full btn-primary bg-gradient-to-r from-blue-600 to-blue-700 hover:from-blue-500 hover:to-blue-600 text-white border-none text-base sm:text-lg shadow-[0_0_30px_rgba(37,99,235,0.3)]"
                  >
                    Login to Account
                  </button>
                  <button
                    onClick={() => setMode('register')}
                    className="w-full btn-primary btn-outline text-base sm:text-lg bg-white/5 border-white/20 hover:bg-white/10 hover:text-white"
                  >
                    Register New Enterprise
                  </button>
                </div>

                <div className="pt-2">
                  <button
                    onClick={onBack}
                    className="text-white/45 hover:text-white transition-colors font-bold tracking-widest text-xs uppercase"
                  >
                    ← Back to Home
                  </button>
                </div>
              </div>
            )}

            {mode && step === 'input' && (
              <div className="animate-in">
                <div className="text-center mb-6 space-y-1.5">
                  <h2 className="font-display text-2xl sm:text-3xl font-black text-white">
                    {mode === 'login' ? text.loginTitle : text.registerTitle}
                  </h2>
                  <p className="text-blue-200/60 font-medium text-sm">
                    {mode === 'login' ? text.phoneSub : text.regSub}
                  </p>
                </div>

                <form onSubmit={handleSubmit} className="space-y-4 animate-in">
                  {mode === 'register' && (
                    <>
                      <input
                        type="text"
                        value={name}
                        onChange={(e) => setName(e.target.value)}
                        className="w-full bg-blue-950/30 border border-blue-500/20 rounded-2xl px-4 py-3.5 text-white text-base font-semibold placeholder-white/30 focus:outline-none focus:border-blue-500 focus:bg-blue-900/25 transition-all"
                        placeholder={text.namePh}
                      />
                      <input
                        type="text"
                        value={companyName}
                        onChange={(e) => setCompanyName(e.target.value)}
                        className="w-full bg-blue-950/30 border border-blue-500/20 rounded-2xl px-4 py-3.5 text-white text-base font-semibold placeholder-white/30 focus:outline-none focus:border-blue-500 focus:bg-blue-900/25 transition-all"
                        placeholder={text.companyPh}
                      />
                      <input
                        type="email"
                        value={email}
                        onChange={(e) => setEmail(e.target.value)}
                        className="w-full bg-blue-950/30 border border-blue-500/20 rounded-2xl px-4 py-3.5 text-white text-base font-semibold placeholder-white/30 focus:outline-none focus:border-blue-500 focus:bg-blue-900/25 transition-all"
                        placeholder={text.emailPh}
                      />
                      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 bg-blue-950/30 border border-blue-500/20 rounded-2xl px-4 py-3">
                        <span className="text-white/60 font-semibold text-sm shrink-0">Company Photo (Optional)</span>
                        <input
                          type="file"
                          accept="image/*"
                          onChange={handlePhotoUpload}
                          className="text-white/80 text-xs w-full sm:w-auto file:mr-3 file:py-1.5 file:px-3 file:rounded-full file:border-0 file:text-xs file:font-bold file:bg-blue-600/20 file:text-blue-400 hover:file:bg-blue-600/30"
                        />
                      </div>
                    </>
                  )}

                  <div className="relative">
                    <div className="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none pr-3">
                      <span className="text-white/55 font-bold text-base">+91</span>
                      <div className="h-5 w-[1px] bg-white/20 ml-3" />
                    </div>
                    <input
                      type="tel"
                      maxLength={10}
                      value={phone}
                      onChange={(e) => setPhone(e.target.value.replace(/\D/g, ''))}
                      className="w-full bg-blue-950/30 border border-blue-500/20 rounded-2xl pl-[4.25rem] pr-4 py-3.5 text-white text-base font-bold placeholder-white/30 focus:outline-none focus:border-blue-500 focus:bg-blue-900/25 transition-all"
                      placeholder={text.phonePh}
                      autoFocus={mode === 'login'}
                    />
                  </div>
                  <input
                    type="password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    className="w-full bg-blue-950/30 border border-blue-500/20 rounded-2xl px-4 py-3.5 text-white text-base font-bold placeholder-white/30 focus:outline-none focus:border-blue-500 focus:bg-blue-900/25 transition-all"
                    placeholder={text.passPh}
                  />

                  {error && <p className="text-red-400 font-semibold text-sm text-center">{error}</p>}

                  <button
                    type="submit"
                    className="w-full btn-primary bg-gradient-to-r from-blue-600 to-blue-700 hover:from-blue-500 hover:to-blue-600 text-white text-base sm:text-lg shadow-[0_0_30px_rgba(37,99,235,0.4)] mt-1"
                  >
                    {mode === 'login' ? text.loginBtn : text.regBtn}
                  </button>
                </form>
              </div>
            )}

            {step === 'loading' && (
              <div className="py-12 flex flex-col items-center justify-center space-y-5 animate-in">
                <div className="relative w-14 h-14">
                  <div className="absolute inset-0 rounded-full border-2 border-white/10" />
                  <div className="absolute inset-0 rounded-full border-2 border-blue-500 border-t-transparent animate-spin" />
                </div>
                <p className="text-sm font-bold text-white/55 uppercase tracking-widest animate-pulse">
                  {text.processing}
                </p>
              </div>
            )}

            {step !== 'loading' && mode && (
              <div className="pt-6 text-center border-t border-white/10 mt-6">
                <button
                  onClick={() => {
                    setMode(null);
                    setStep('input');
                    setError('');
                  }}
                  className="text-white/45 hover:text-white transition-colors font-bold tracking-widest text-xs uppercase"
                >
                  ← Change Option
                </button>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
