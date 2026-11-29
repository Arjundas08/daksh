import React, { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { apiJson } from '../utils/api';
import { SKILL_ICONS } from '../utils/constants';

const TIER_COLORS = {
  Platinum: 'from-cyan-400 to-indigo-400 text-cyan-200 border-cyan-400/40',
  Gold: 'from-amber-400 to-orange-400 text-amber-200 border-amber-400/40',
  Silver: 'from-slate-300 to-slate-400 text-slate-200 border-slate-400/40',
  Starter: 'from-emerald-400 to-teal-400 text-emerald-200 border-emerald-400/40',
};

const COMPONENT_LABELS = {
  profile_completeness: 'Profile Completeness',
  identity_verification: 'Identity Verification',
  completed_jobs: 'Completed Jobs Track Record',
  contract_reliability: 'Contract Reliability',
  safety_compliance: 'Safety Compliance',
};

export default function VerifyWorker() {
  const { workerId } = useParams();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    setLoading(true);
    apiJson(`/api/workers/${encodeURIComponent(workerId)}/verify`)
      .then((res) => setData(res))
      .catch((err) => setError(err.message || 'Credential not found'))
      .finally(() => setLoading(false));
  }, [workerId]);

  if (loading) {
    return (
      <div className="w-full max-w-md mx-auto text-white flex items-center justify-center py-12">
        <div className="card-glass w-full p-8 text-center space-y-4">
          <div className="w-10 h-10 border-4 border-amber-500 border-t-transparent rounded-full animate-spin mx-auto" />
          <p className="text-white/60 text-sm font-medium">Verifying DAKSH Digital Credential...</p>
        </div>
      </div>
    );
  }

  if (error || !data?.verified) {
    return (
      <div className="w-full max-w-md mx-auto text-white flex items-center justify-center py-8">
        <div className="card-glass w-full border-rose-500/30 p-8 text-center space-y-4">
          <div className="text-4xl">❌</div>
          <h1 className="font-display text-xl font-bold">Invalid or Unverified Credential</h1>
          <p className="text-white/60 text-sm">{error}</p>
          <div className="pt-2">
            <Link
              to="/"
              className="inline-block px-6 py-3 rounded-2xl bg-gradient-to-r from-orange-500 to-amber-500 text-white font-bold hover:brightness-110 transition shadow-lg shadow-orange-500/25"
            >
              Go to DAKSH Home
            </Link>
          </div>
        </div>
      </div>
    );
  }

  const { worker, trust_score: ts, recent_completed_jobs: jobs } = data;
  const tierStyle = TIER_COLORS[ts.tier] || TIER_COLORS.Starter;

  return (
    <div className="w-full max-w-2xl mx-auto text-white py-4 space-y-6">
        <div className="flex items-center justify-between">
          <Link to="/" className="text-amber-400 font-bold text-lg tracking-tight">
            DAKSH <span className="text-xs text-slate-400 font-normal">Verified Credential</span>
          </Link>
          <span className="px-3 py-1 rounded-full text-xs font-semibold bg-emerald-500/15 text-emerald-300 border border-emerald-500/30">
            ✓ Authentic Record
          </span>
        </div>

        {/* Worker Header Card */}
        <div className="bg-white/5 border border-white/10 rounded-3xl p-6 backdrop-blur-xl">
          <div className="flex flex-col sm:flex-row items-center gap-5">
            {worker.photo ? (
              <img
                src={worker.photo}
                alt={worker.name}
                className="w-20 h-20 rounded-2xl object-cover border-2 border-amber-500/40"
              />
            ) : (
              <div className="w-20 h-20 rounded-2xl bg-amber-500/15 border border-amber-500/30 flex items-center justify-center text-3xl">
                {SKILL_ICONS[worker.skill] || '👷'}
              </div>
            )}

            <div className="flex-1 text-center sm:text-left">
              <h1 className="text-2xl font-bold">{worker.name}</h1>
              <p className="text-amber-300 font-medium text-sm">
                {SKILL_ICONS[worker.skill] || '👷'} {worker.skill}
                {worker.experience ? ` • ${worker.experience}` : ''}
              </p>
              <p className="text-slate-400 text-xs mt-1">
                📍 {worker.location || 'India'} • Jobs Completed: {worker.jobs_completed || 0}
              </p>
            </div>

            <div className={`px-4 py-3 rounded-2xl border bg-gradient-to-br bg-opacity-10 text-center ${tierStyle}`}>
              <div className="text-2xl font-extrabold">{ts.total_score}/100</div>
              <div className="text-[11px] uppercase tracking-wider font-semibold">{ts.tier} Trust</div>
            </div>
          </div>

          {ts.verified_badges?.length > 0 && (
            <div className="flex flex-wrap gap-2 mt-5 pt-4 border-t border-white/10">
              {ts.verified_badges.map((badge) => (
                <span
                  key={badge}
                  className="px-3 py-1 rounded-full text-xs font-medium bg-white/10 text-slate-200 border border-white/10"
                >
                  🏅 {badge}
                </span>
              ))}
            </div>
          )}
        </div>

        {/* Dynamic Trust Score Breakdown */}
        <div className="bg-white/5 border border-white/10 rounded-3xl p-6">
          <h2 className="text-base font-bold mb-4">Dynamic Trust Score Breakdown</h2>
          <div className="space-y-3">
            {Object.entries(ts.components || {}).map(([key, val]) => {
              const pct = Math.round((val.score / val.max) * 100);
              return (
                <div key={key}>
                  <div className="flex justify-between text-xs mb-1">
                    <span className="text-slate-300">{COMPONENT_LABELS[key] || key}</span>
                    <span className="text-amber-300 font-semibold">
                      {val.score} / {val.max}
                    </span>
                  </div>
                  <div className="h-2 rounded-full bg-white/10 overflow-hidden">
                    <div
                      className="h-full rounded-full bg-gradient-to-r from-amber-500 to-emerald-400"
                      style={{ width: `${pct}%` }}
                    />
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Verified Completed Work History */}
        <div className="bg-white/5 border border-white/10 rounded-3xl p-6">
          <h2 className="text-base font-bold mb-3">Recent Verified Work History</h2>
          {jobs?.length > 0 ? (
            <div className="space-y-3">
              {jobs.map((j, idx) => (
                <div
                  key={`${j.job_title}-${idx}`}
                  className="flex items-center justify-between p-3 rounded-xl bg-white/5 border border-white/5"
                >
                  <div>
                    <div className="font-semibold text-sm">{j.job_title}</div>
                    <div className="text-xs text-slate-400">
                      {j.contractor_name} • {j.location}
                    </div>
                  </div>
                  <div className="text-emerald-300 font-bold text-sm">₹{j.amount}</div>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-sm text-slate-400">No completed contracts recorded yet.</p>
          )}
        </div>
    </div>
  );
}
