import React, { useState } from 'react';
import { signInWithPopup } from 'firebase/auth';
import { auth, googleProvider, isFirebaseConfigured } from '../firebase';

export default function WorkerAuth({ language, onAuthSuccess, onBack }) {
  const [mode, setMode] = useState(null); // 'login' | 'register'
  const [step, setStep] = useState('input'); // 'input' | 'loading'
  
  // Form fields
  const [phone, setPhone] = useState('');
  const [password, setPassword] = useState('');
  const [username, setUsername] = useState('');
  const [email, setEmail] = useState('');
  const [photo, setPhoto] = useState('');
  
  const [error, setError] = useState('');

  const text = language === 'hi' ? {
    loginTitle: 'लॉगिन करें',
    registerTitle: 'नया अकाउंट बनाएं',
    phoneSub: 'अपने अकाउंट में लॉगिन करें',
    regSub: 'अपना विवरण दर्ज करें',
    phonePh: '10 अंकों का नंबर',
    passPh: 'अपना पासवर्ड डालें',
    userPh: 'पूरा नाम',
    emailPh: 'ईमेल (वैकल्पिक)',
    loginBtn: 'लॉगिन करें',
    regBtn: 'रजिस्टर करें',
    errorPhone: 'कृपया सही 10 अंकों का नंबर डालें',
    errorPass: 'पासवर्ड कम से कम 6 अक्षरों का होना चाहिए',
    errorUser: 'कृपया अपना नाम दर्ज करें',
    processing: 'कृपया प्रतीक्षा करें...',
    googleBtn: 'Google से जारी रखें'
  } : {
    loginTitle: 'Login to DAKSH',
    registerTitle: 'Register New Account',
    phoneSub: 'Access your account',
    regSub: 'Enter your details below',
    phonePh: '10-digit mobile number',
    passPh: 'Enter Password',
    userPh: 'Full Name',
    emailPh: 'Email Address (Optional)',
    loginBtn: 'Login',
    regBtn: 'Register',
    errorPhone: 'Please enter a valid 10-digit number',
    errorPass: 'Password must be at least 6 characters',
    errorUser: 'Please enter your full name',
    processing: 'Authenticating...',
    googleBtn: 'Continue with Google'
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    // Validation
    if (phone.length < 10) {
      setError(text.errorPhone);
      return;
    }
    if (password.length < 6) {
      setError(text.errorPass);
      return;
    }
    if (mode === 'register' && username.trim() === '') {
      setError(text.errorUser);
      return;
    }
    
    setError('');
    setStep('loading');

    // Simulate small network delay for smooth UI
    setTimeout(() => {
      onAuthSuccess({
        mode,
        phone,
        password,
        username,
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

  const handleGoogleAuth = async () => {
    if (!isFirebaseConfigured || !auth || !googleProvider) {
      setError('Google Sign-In is not configured.');
      return;
    }
    try {
      setStep('loading');
      const result = await signInWithPopup(auth, googleProvider);
      await onAuthSuccess({
        mode: 'google',
        google_uid: result.user.uid,
        name: result.user.displayName || '',
        email: result.user.email || '',
        photo: result.user.photoURL || '',
      });
    } catch (err) {
      setError(err.message || 'Google Auth failed.');
      setStep('input');
    }
  };

  return (
    <div className="w-full max-w-5xl mx-auto py-2 sm:py-6 animate-in">
      <div className="grid md:grid-cols-2 gap-8 lg:gap-14 items-center">
        {/* Left Side: Typography & Branding */}
        <div className="hidden md:flex flex-col justify-center space-y-5">
          <div className="w-14 h-14 rounded-2xl bg-gradient-to-br from-orange-400 to-orange-600 flex items-center justify-center shadow-2xl shadow-orange-500/40">
            <span className="font-display text-white font-black text-2xl">D</span>
          </div>
          <h1 className="font-display text-5xl lg:text-7xl font-black text-white leading-[1.08] tracking-tight">
            Empowering <br />
            <span className="gradient-text">Bharat&apos;s</span> <br />
            Workforce.
          </h1>
          <p className="text-lg text-white/65 font-medium max-w-md leading-relaxed">
            Join 50,000+ workers securing verified jobs, daily payouts, and digital identity.
          </p>
        </div>

        {/* Right Side: Glassmorphic Auth Panel */}
        <div className="w-full max-w-md mx-auto md:ml-auto md:mr-0">
          {/* Mobile Branding */}
          <div className="md:hidden text-center mb-6 space-y-1.5">
            <h1 className="font-display text-3xl font-black text-white">Worker Portal</h1>
            <p className="text-white/60 text-sm">Empowering Bharat&apos;s Workforce</p>
          </div>

          <div className="card-glass p-6 sm:p-8 lg:p-10 border border-white/20 bg-slate-950/60 backdrop-blur-2xl shadow-[0_20px_60px_rgba(0,0,0,0.5)] rounded-[2rem]">
            {/* 1. Selection Screen */}
            {!mode && (
              <div className="space-y-6 text-center animate-in">
                <div className="space-y-1.5">
                  <h2 className="font-display text-3xl font-black text-white">Welcome</h2>
                  <p className="text-white/55 font-medium text-sm">Choose how you want to continue</p>
                </div>

                <div className="space-y-3.5 pt-2">
                  <button
                    onClick={() => setMode('login')}
                    className="w-full btn-primary btn-orange text-base sm:text-lg shadow-[0_0_30px_rgba(249,115,22,0.3)]"
                  >
                    Login to Account
                  </button>
                  <button
                    onClick={() => setMode('register')}
                    className="w-full btn-primary btn-outline text-base sm:text-lg bg-white/5 border-white/20 hover:bg-white/10 hover:text-white"
                  >
                    Register New Account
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

            {/* 2. Input Screen */}
            {mode && step === 'input' && (
              <div className="animate-in">
                <div className="text-center mb-6 space-y-1.5">
                  <h2 className="font-display text-2xl sm:text-3xl font-black text-white">
                    {mode === 'login' ? text.loginTitle : text.registerTitle}
                  </h2>
                  <p className="text-white/60 font-medium text-sm">
                    {mode === 'login' ? text.phoneSub : text.regSub}
                  </p>
                </div>

                <form onSubmit={handleSubmit} className="space-y-4 animate-in">
                  {/* Registration extra fields */}
                  {mode === 'register' && (
                    <>
                      <input
                        type="text"
                        value={username}
                        onChange={(e) => setUsername(e.target.value)}
                        className="w-full bg-white/5 border border-white/10 rounded-2xl px-4 py-3.5 text-white text-base font-semibold placeholder-white/30 focus:outline-none focus:border-orange-500 focus:bg-white/10 transition-all"
                        placeholder={text.userPh}
                      />
                      <input
                        type="email"
                        value={email}
                        onChange={(e) => setEmail(e.target.value)}
                        className="w-full bg-white/5 border border-white/10 rounded-2xl px-4 py-3.5 text-white text-base font-semibold placeholder-white/30 focus:outline-none focus:border-orange-500 focus:bg-white/10 transition-all"
                        placeholder={text.emailPh}
                      />
                      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 bg-white/5 border border-white/10 rounded-2xl px-4 py-3">
                        <span className="text-white/60 font-semibold text-sm shrink-0">Profile Photo (Optional)</span>
                        <input
                          type="file"
                          accept="image/*"
                          onChange={handlePhotoUpload}
                          className="text-white/80 text-xs w-full sm:w-auto file:mr-3 file:py-1.5 file:px-3 file:rounded-full file:border-0 file:text-xs file:font-bold file:bg-orange-500/20 file:text-orange-400 hover:file:bg-orange-500/30"
                        />
                      </div>
                    </>
                  )}

                  {/* Phone Field */}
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
                      className="w-full bg-white/5 border border-white/10 rounded-2xl pl-[4.25rem] pr-4 py-3.5 text-white text-base font-bold placeholder-white/30 focus:outline-none focus:border-orange-500 focus:bg-white/10 transition-all"
                      placeholder={text.phonePh}
                      autoFocus={mode === 'login'}
                    />
                  </div>

                  {/* Password Field */}
                  <input
                    type="password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    className="w-full bg-white/5 border border-white/10 rounded-2xl px-4 py-3.5 text-white text-base font-bold placeholder-white/30 focus:outline-none focus:border-orange-500 focus:bg-white/10 transition-all"
                    placeholder={text.passPh}
                  />

                  {error && <p className="text-red-400 font-semibold text-sm text-center">{error}</p>}

                  <button
                    type="submit"
                    className="w-full btn-primary btn-orange text-base sm:text-lg shadow-[0_0_30px_rgba(249,115,22,0.3)] mt-1"
                  >
                    {mode === 'login' ? text.loginBtn : text.regBtn}
                  </button>

                  <div className="flex items-center gap-4 pt-2">
                    <div className="flex-1 border-t border-white/10" />
                    <span className="text-white/35 text-[10px] font-black tracking-widest uppercase">Or</span>
                    <div className="flex-1 border-t border-white/10" />
                  </div>

                  <button
                    type="button"
                    onClick={handleGoogleAuth}
                    className="w-full flex items-center justify-center gap-3 bg-white hover:bg-gray-100 text-slate-900 text-sm font-bold py-3.5 rounded-2xl transition-all shadow-lg active:scale-[0.98]"
                  >
                    <img src="https://www.svgrepo.com/show/475656/google-color.svg" alt="Google" className="w-5 h-5" />
                    {text.googleBtn}
                  </button>
                </form>
              </div>
            )}

            {step === 'loading' && (
              <div className="py-12 flex flex-col items-center justify-center space-y-5 animate-in">
                <div className="relative w-14 h-14">
                  <div className="absolute inset-0 rounded-full border-2 border-white/10" />
                  <div className="absolute inset-0 rounded-full border-2 border-orange-500 border-t-transparent animate-spin" />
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
