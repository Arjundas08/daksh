import React from 'react';
import { describe, expect, it, vi, beforeEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import ErrorBoundary from '../components/ErrorBoundary';
import VerifyWorker from '../components/VerifyWorker';

describe('ErrorBoundary', () => {
  it('renders children when there is no error', () => {
    render(
      <ErrorBoundary>
        <div>Healthy App</div>
      </ErrorBoundary>
    );
    expect(screen.getByText('Healthy App')).toBeInTheDocument();
  });
});

describe('VerifyWorker Public QR Page', () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  it('renders verified worker credential and trust score breakdown', async () => {
    globalThis.fetch = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        verified: true,
        credential_id: 'w-123',
        worker: {
          id: 'w-123',
          name: 'Ramesh Kumar',
          skill: 'Mason',
          location: 'Hyderabad, TS',
          experience: '6 years',
          jobs_completed: 4,
          is_verified: true,
        },
        trust_score: {
          worker_id: 'w-123',
          total_score: 84,
          tier: 'Gold',
          components: {
            profile_completeness: { score: 20, max: 25 },
            identity_verification: { score: 15, max: 15 },
            completed_jobs: { score: 28, max: 35 },
          },
          verified_badges: ['Identity Verified', 'Field Tested'],
        },
        recent_completed_jobs: [
          {
            job_title: 'Tower Brickwork',
            contractor_name: 'Vikram Infra',
            location: 'Gachibowli',
            amount: 4500,
          },
        ],
      }),
    });

    render(
      <MemoryRouter initialEntries={['/verify/w-123']}>
        <Routes>
          <Route path="/verify/:workerId" element={<VerifyWorker />} />
        </Routes>
      </MemoryRouter>
    );

    await waitFor(() => {
      expect(screen.getByText('Ramesh Kumar')).toBeInTheDocument();
    });
    expect(screen.getByText('84/100')).toBeInTheDocument();
    expect(screen.getByText('Gold Trust')).toBeInTheDocument();
    expect(screen.getByText('Tower Brickwork')).toBeInTheDocument();
  });
});
