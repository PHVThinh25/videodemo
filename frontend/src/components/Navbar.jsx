import React from 'react'
import { Link } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'

export default function Navbar(){
  const { isAuthenticated, logout } = useAuth()
  return (
    <header className="bg-white border-b">
      <nav className="container mx-auto p-4 flex items-center justify-between">
        <div className="font-semibold">VSA</div>
        <div className="space-x-4">
          {isAuthenticated && <>
            <Link to="/" className="hover:underline">Dashboard</Link>
            <Link to="/videos" className="hover:underline">Videos</Link>
            <Link to="/facebook" className="hover:underline">Facebook</Link><button onClick={logout} className="ml-4 px-3 py-1 rounded bg-gray-900 text-white">Logout</button>
          </>}
          {!isAuthenticated && <Link to="/login" className="px-3 py-1 rounded bg-gray-900 text-white">Login</Link>}
        </div>
      </nav>
    </header>
  )
}
