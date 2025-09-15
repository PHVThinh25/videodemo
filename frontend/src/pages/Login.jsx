    import React, { useState } from 'react'
    import { useAuth } from '../hooks/useAuth'

    export default function Login(){
      const { login } = useAuth()
      const [email, setEmail] = useState('')
      const [password, setPassword] = useState('')
      const [error, setError] = useState('')

      const onSubmit = async (e) => {
        e.preventDefault()
        setError('')
        const ok = await login(email, password)
        if(!ok) setError('Invalid credentials')
      }

      return (
        <div className="max-w-md mx-auto bg-white rounded-2xl shadow p-6 mt-12">
          <h1 className="text-xl font-semibold mb-4">Login</h1>
          <form onSubmit={onSubmit} className="space-y-4">
            <input className="w-full border rounded px-3 py-2" placeholder="Email" value={email} onChange={e=>setEmail(e.target.value)} />
            <input type="password" className="w-full border rounded px-3 py-2" placeholder="Password" value={password} onChange={e=>setPassword(e.target.value)} />
            {error && <div className="text-red-600 text-sm">{error}</div>}
            <button className="w-full bg-gray-900 text-white rounded py-2">Login</button>
          </form>
        </div>
      )
    }
    