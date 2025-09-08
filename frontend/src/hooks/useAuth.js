import { useState, useEffect } from 'react'
import { ethers } from 'ethers'
import { toast } from 'react-toastify'
import { useWallet } from '../contexts/WalletContext'
import { authAPI } from '../services/api'

export const useAuth = () => {
  const [isAuthenticated, setIsAuthenticated] = useState(false)
  const [isAuthenticating, setIsAuthenticating] = useState(false)
  const { account, signer, isConnected } = useWallet()

  useEffect(() => {
    const token = localStorage.getItem('authToken')
    if (token && isConnected) {
      setIsAuthenticated(true)
    } else {
      setIsAuthenticated(false)
    }
  }, [isConnected])

  const authenticate = async () => {
    if (!isConnected || !account || !signer) {
      toast.error('Please connect your wallet first')
      return false
    }

    setIsAuthenticating(true)
    try {
      // Get nonce from backend
      const { nonce } = await authAPI.getNonce(account)
      
      // Sign the nonce
      const message = `Signing a one-time nonce: ${nonce}`
      const signature = await signer.signMessage(message)
      
      // Login with signature
      const { token } = await authAPI.login(account, signature)
      
      // Store token
      localStorage.setItem('authToken', token)
      setIsAuthenticated(true)
      
      toast.success('Authentication successful!')
      return true
    } catch (error) {
      console.error('Authentication error:', error)
      toast.error('Authentication failed')
      return false
    } finally {
      setIsAuthenticating(false)
    }
  }

  const logout = () => {
    localStorage.removeItem('authToken')
    setIsAuthenticated(false)
    toast.info('Logged out successfully')
  }

  return {
    isAuthenticated,
    isAuthenticating,
    authenticate,
    logout,
  }
}