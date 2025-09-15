    import React from 'react'
    import { Routes, Route, Navigate } from 'react-router-dom'
    import Login from '../pages/Login'
    import Dashboard from '../pages/Dashboard'
    import Videos from '../pages/Videos'
import Facebook from '../pages/Facebook'    import ProtectedRoute from '../components/ProtectedRoute'

    export default function AppRoutes(){
      return (
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
          <Route path="/videos" element={<ProtectedRoute><Videos /></ProtectedRoute>} /></ProtectedRoute>} />
          <Route path="*" element={<Navigate to="/" />} />
        </Routes>
      )
    }
    