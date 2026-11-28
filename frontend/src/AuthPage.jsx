import React, { useState } from 'react';
import { Shield, Mail, Lock, User, Eye, EyeOff, ArrowRight, Sparkles } from 'lucide-react';
import { login, register } from './api';

export default function AuthPage({ onAuthenticated }) {
  const [mode, setMode] = useState('login');
  const [form, setForm] = useState({ name:'', email:'', password:'', confirm:'' });
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const submit = async (e) => {
    e.preventDefault(); setError('');
    if (mode === 'register' && form.password !== form.confirm) return setError('Passwords do not match.');
    setLoading(true);
    try {
      const data = mode === 'login' ? await login(form.email, form.password) : await register(form.name, form.email, form.password);
      onAuthenticated(data.user);
    } catch (err) {
      if (!err.response) setError('Cannot reach the JobShield backend. Start Flask on http://127.0.0.1:5000 and try again.');
      else setError(err.response?.data?.error || `Authentication failed (HTTP ${err.response.status}).`);
    }
    finally { setLoading(false); }
  };

  return <div className="auth-shell">
    <div className="auth-glow glow-one"/><div className="auth-glow glow-two"/>
    <div className="auth-layout">
      <section className="auth-brand-panel">
        <div className="auth-brand"><div className="auth-logo"><Shield size={34}/></div><div><div className="auth-brand-name">JobShield AI</div><div className="auth-brand-tag">Verification System</div></div></div>
        <div className="auth-kicker"><Sparkles size={15}/> Evidence-based opportunity screening</div>
        <h1>Verify before you trust.</h1>
        <p>Screen job and internship messages using evidence extraction, rule-based risk signals, machine learning and public web verification.</p>
        <div className="auth-points"><span>✓ Fee & payment detection</span><span>✓ Organization & opportunity separation</span><span>✓ ML fraud-content analysis</span><span>✓ Explainable verification results</span></div>
      </section>
      <section className="auth-card">
        <div className="auth-tabs"><button className={mode==='login'?'active':''} onClick={()=>{setMode('login');setError('')}}>Sign in</button><button className={mode==='register'?'active':''} onClick={()=>{setMode('register');setError('')}}>Create account</button></div>
        <div className="auth-heading"><h2>{mode==='login'?'Welcome back':'Create your account'}</h2><p>{mode==='login'?'Continue to your verification dashboard.':'Save verification history and manage your account.'}</p></div>
        {error && <div className="auth-error">{error}</div>}
        <form onSubmit={submit}>
          {mode==='register' && <label className="auth-field"><span>Full name</span><div><User size={17}/><input value={form.name} onChange={e=>setForm({...form,name:e.target.value})} placeholder="Your name" autoComplete="name"/></div></label>}
          <label className="auth-field"><span>Email address</span><div><Mail size={17}/><input type="email" value={form.email} onChange={e=>setForm({...form,email:e.target.value})} placeholder="you@example.com" autoComplete="email" required/></div></label>
          <label className="auth-field"><span>Password</span><div><Lock size={17}/><input type={showPassword?'text':'password'} value={form.password} onChange={e=>setForm({...form,password:e.target.value})} placeholder="Minimum 8 characters" autoComplete={mode==='login'?'current-password':'new-password'} required/><button type="button" className="password-eye" onClick={()=>setShowPassword(!showPassword)}>{showPassword?<EyeOff size={17}/>:<Eye size={17}/>}</button></div></label>
          {mode==='register' && <label className="auth-field"><span>Confirm password</span><div><Lock size={17}/><input type={showPassword?'text':'password'} value={form.confirm} onChange={e=>setForm({...form,confirm:e.target.value})} placeholder="Re-enter password" autoComplete="new-password" required/></div></label>}
          <button className="auth-submit" disabled={loading}>{loading?'Please wait...':mode==='login'?'Sign in to JobShield':'Create secure account'}<ArrowRight size={18}/></button>
        </form>
        <div className="auth-footnote">Your password is securely hashed on the backend. It is never stored as plain text.</div>
      </section>
    </div>
  </div>;
}
