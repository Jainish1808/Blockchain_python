import React, { useState, useEffect } from 'react'
import { FileText, Calendar, Hash, User, RefreshCw, AlertCircle } from 'lucide-react'
import { toast } from 'react-toastify'
import { useWallet } from '../contexts/WalletContext'
import { useAuth } from '../hooks/useAuth'
import { documentAPI } from '../services/api'

const MyDocuments = () => {
  const [documents, setDocuments] = useState([])
  const [isLoading, setIsLoading] = useState(false)
  
  const { isConnected } = useWallet()
  const { isAuthenticated, authenticate, isAuthenticating } = useAuth()

  useEffect(() => {
    if (isConnected && isAuthenticated) {
      loadDocuments()
    }
  }, [isConnected, isAuthenticated])

  const loadDocuments = async () => {
    if (!isConnected) {
      toast.error('Please connect your wallet first')
      return
    }

    if (!isAuthenticated) {
      const success = await authenticate()
      if (!success) return
    }

    setIsLoading(true)
    try {
      const docs = await documentAPI.getMyDocuments()
      setDocuments(docs)
    } catch (error) {
      console.error('Error loading documents:', error)
      toast.error(error.response?.data?.detail || 'Failed to load documents')
    } finally {
      setIsLoading(false)
    }
  }

  const formatTimestamp = (timestamp) => {
    return new Date(timestamp * 1000).toLocaleString()
  }

  const formatAddress = (address) => {
    return `${address.slice(0, 6)}...${address.slice(-4)}`
  }

  const formatHash = (hash) => {
    return `${hash.slice(0, 8)}...${hash.slice(-8)}`
  }

  return (
    <div className="max-w-6xl mx-auto space-y-8">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">My Documents</h1>
          <p className="text-gray-600 mt-2">
            View and manage your blockchain-stored documents
          </p>
        </div>
        
        <button
          onClick={loadDocuments}
          disabled={!isConnected || isLoading || isAuthenticating}
          className="btn-primary flex items-center space-x-2"
        >
          <RefreshCw className={`h-4 w-4 ${isLoading ? 'animate-spin' : ''}`} />
          <span>
            {isAuthenticating
              ? 'Authenticating...'
              : isLoading
              ? 'Loading...'
              : 'Refresh'}
          </span>
        </button>
      </div>

      {!isConnected && (
        <div className="card bg-yellow-50 border-yellow-200">
          <div className="flex items-center space-x-3">
            <AlertCircle className="h-5 w-5 text-yellow-600" />
            <p className="text-yellow-800">Please connect your wallet to view your documents</p>
          </div>
        </div>
      )}

      {isConnected && documents.length === 0 && !isLoading && (
        <div className="card text-center py-12">
          <FileText className="h-16 w-16 text-gray-400 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">No documents found</h3>
          <p className="text-gray-600 mb-6">
            You haven't uploaded any documents yet. Start by uploading your first document.
          </p>
          <a href="/upload" className="btn-primary">
            Upload Document
          </a>
        </div>
      )}

      {documents.length > 0 && (
        <div className="space-y-4">
          <div className="text-sm text-gray-600">
            Found {documents.length} document{documents.length !== 1 ? 's' : ''}
          </div>
          
          <div className="grid gap-6">
            {documents.map((doc, index) => (
              <div key={index} className="card hover:shadow-lg transition-shadow">
                <div className="flex items-start justify-between">
                  <div className="flex items-start space-x-4">
                    <div className="p-3 bg-primary-100 rounded-lg">
                      <FileText className="h-6 w-6 text-primary-600" />
                    </div>
                    
                    <div className="space-y-3 flex-1">
                      <div className="grid md:grid-cols-2 gap-4">
                        <div className="space-y-2">
                          <div className="flex items-center space-x-2">
                            <Hash className="h-4 w-4 text-gray-400" />
                            <span className="text-sm font-medium text-gray-700">File Hash</span>
                          </div>
                          <p className="text-sm font-mono bg-gray-100 px-2 py-1 rounded">
                            {formatHash(doc.file_hash)}
                          </p>
                        </div>
                        
                        <div className="space-y-2">
                          <div className="flex items-center space-x-2">
                            <User className="h-4 w-4 text-gray-400" />
                            <span className="text-sm font-medium text-gray-700">Owner</span>
                          </div>
                          <p className="text-sm font-mono bg-gray-100 px-2 py-1 rounded">
                            {formatAddress(doc.owner)}
                          </p>
                        </div>
                      </div>
                      
                      <div className="space-y-2">
                        <div className="flex items-center space-x-2">
                          <Calendar className="h-4 w-4 text-gray-400" />
                          <span className="text-sm font-medium text-gray-700">Upload Time</span>
                        </div>
                        <p className="text-sm text-gray-600">
                          {formatTimestamp(doc.timestamp)}
                        </p>
                      </div>
                      
                      <div className="space-y-2">
                        <div className="flex items-center space-x-2">
                          <span className="text-sm font-medium text-gray-700">Encrypted Metadata</span>
                        </div>
                        <div className="bg-gray-100 p-3 rounded-lg">
                          <p className="text-xs font-mono text-gray-600 break-all">
                            {doc.encrypted_metadata.slice(0, 100)}...
                          </p>
                        </div>
                      </div>
                    </div>
                  </div>
                  
                  <div className="flex flex-col space-y-2">
                    <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
                      Verified
                    </span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

export default MyDocuments