import React from 'react'
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import { ToastContainer } from 'react-toastify'
import 'react-toastify/dist/ReactToastify.css'

import { WalletProvider } from './contexts/WalletContext'
import Navbar from './components/Navbar'
import Home from './pages/Home'
import Upload from './pages/Upload'
import MyDocuments from './pages/MyDocuments'
import Verify from './pages/Verify'

function App() {
  console.log('App component rendering...')
  
  // Simple fallback in case of errors
  try {
    return (
      <WalletProvider>
        <Router>
          <div className="min-h-screen bg-gray-50">
            <Navbar />
            <main className="container mx-auto px-4 py-8">
              <Routes>
                <Route path="/" element={<Home />} />
                <Route path="/upload" element={<Upload />} />
                <Route path="/documents" element={<MyDocuments />} />
                <Route path="/verify" element={<Verify />} />
              </Routes>
            </main>
            <ToastContainer
              position="top-right"
              autoClose={5000}
              hideProgressBar={false}
              newestOnTop={false}
              closeOnClick
              rtl={false}
              pauseOnFocusLoss
              draggable
              pauseOnHover
            />
          </div>
        </Router>
      </WalletProvider>
    )
  } catch (error) {
    console.error('App rendering error:', error)
    return (
      <div style={{ padding: '20px', fontFamily: 'Arial, sans-serif' }}>
        <h1>Document Vault</h1>
        <p>Loading application...</p>
        <p>If this message persists, please check the browser console for errors.</p>
      </div>
    )
  }
}

export default App