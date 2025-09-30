import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useForm } from 'react-hook-form';
import { useAuth } from '../context/AuthContext.jsx';

export default function RegisterPage() {
  const { register: registerUser } = useAuth();
  const navigate = useNavigate();
  const [error, setError] = useState(null);
  const {
    register,
    handleSubmit,
    formState: { isSubmitting }
  } = useForm();

  const onSubmit = handleSubmit(async (values) => {
    try {
      setError(null);
      await registerUser(values);
      navigate('/');
    } catch (err) {
      const message = Array.isArray(err.response?.data?.error)
        ? err.response.data.error[0]?.msg
        : err.response?.data?.error;
      setError(message ?? 'Registration failed.');
    }
  });

  return (
    <div className="flex min-h-screen items-center justify-center bg-slate-100">
      <div className="w-full max-w-md rounded-2xl bg-white p-10 shadow-lg">
        <h1 className="text-2xl font-semibold text-slate-800">Create your account</h1>
        <p className="mt-2 text-sm text-slate-500">Join the free, open-source AI therapy companion.</p>
        <form onSubmit={onSubmit} className="mt-6 flex flex-col gap-4">
          <label className="text-sm font-medium text-slate-600">
            Full name
            <input
              type="text"
              className="mt-1 w-full rounded-md border border-slate-200 px-3 py-2 focus:border-primary focus:outline-none"
              {...register('full_name', { required: true })}
            />
          </label>
          <label className="text-sm font-medium text-slate-600">
            Email address
            <input
              type="email"
              className="mt-1 w-full rounded-md border border-slate-200 px-3 py-2 focus:border-primary focus:outline-none"
              {...register('email', { required: true })}
            />
          </label>
          <label className="text-sm font-medium text-slate-600">
            Password
            <input
              type="password"
              className="mt-1 w-full rounded-md border border-slate-200 px-3 py-2 focus:border-primary focus:outline-none"
              {...register('password', { required: true, minLength: 8 })}
            />
          </label>
          <label className="text-sm font-medium text-slate-600">
            Preferred language
            <select
              className="mt-1 w-full rounded-md border border-slate-200 px-3 py-2 focus:border-primary focus:outline-none"
              {...register('preferred_language', { required: true })}
              defaultValue="en"
            >
              <option value="en">English</option>
              <option value="hi">Hindi</option>
              <option value="ta">Tamil</option>
              <option value="bn">Bengali</option>
            </select>
          </label>
          {error && <p className="text-sm text-red-600">{error}</p>}
          <button
            type="submit"
            disabled={isSubmitting}
            className="rounded-md bg-primary px-4 py-2 text-white transition hover:bg-primary/90 disabled:opacity-50"
          >
            {isSubmitting ? 'Creating account…' : 'Sign up'}
          </button>
        </form>
        <p className="mt-4 text-sm text-slate-500">
          Already have an account?{' '}
          <Link to="/login" className="text-primary hover:underline">
            Sign in
          </Link>
        </p>
      </div>
    </div>
  );
}
