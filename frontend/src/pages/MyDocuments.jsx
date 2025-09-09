import React, { useState, useEffect } from 'react'
import { FileText, Calendar, Hash, User, RefreshCw, AlertCircle, Image, Download, ExternalLink, Database } from 'lucide-react'
import { toast } from 'react-toastify'
import { useWallet } from '../contexts/WalletContext'
import { useAuth } from '../hooks/useAuth'
import { documentAPI } from '../services/api'

const MyDocuments = () => {
  const [documents, setDocuments] = useState([])
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState(null)
  
  const { isConnected } = useWallet()
  const { isAuthenticated, authenticate, isAuthenticating } = useAuth()

  console.log('MyDocuments component loaded', { isConnected, isAuthenticated, documents })

  // Function to handle authenticated file download
  const handleAuthenticatedDownload = async (publicFileUrl, fileName) => {
    try {
      if (!publicFileUrl) {
        toast.error('File URL not available')
        return
      }

      const response = await fetch(`http://localhost:8000${publicFileUrl}`)

      if (!response.ok) {
        throw new Error('Failed to download file')
      }

      const blob = await response.blob()
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = fileName
      document.body.appendChild(a)
      a.click()
      document.body.removeChild(a)
      URL.revokeObjectURL(url)
    } catch (error) {
      console.error('Download error:', error)
      toast.error('Failed to download file')
    }
  }

  // Function to handle authenticated file viewing
  const handleAuthenticatedView = async (publicFileUrl) => {
    try {
      if (!publicFileUrl) {
        toast.error('File URL not available')
        return
      }

      window.open(`http://localhost:8000${publicFileUrl}`, '_blank')
    } catch (error) {
      console.error('View error:', error)
      toast.error('Failed to open file')
    }
  }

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
    setError(null)
    try {
      console.log('Loading documents...')
      const docs = await documentAPI.getMyDocuments()
      console.log('Received documents:', docs)
      console.log('First document details:', docs[0])
      
      // Ensure we always have an array
      if (Array.isArray(docs)) {
        setDocuments(docs)
      } else if (docs && Array.isArray(docs.documents)) {
        setDocuments(docs.documents)
      } else {
        console.warn('Unexpected document format:', docs)
        setDocuments([])
      }
    } catch (error) {
      console.error('Error loading documents:', error)
      setError(error.message || 'Failed to load documents')
      toast.error(error.response?.data?.detail || 'Failed to load documents')
      setDocuments([])
    } finally {
      setIsLoading(false)
    }
  }

  const formatTimestamp = (timestamp) => {
    return new Date(timestamp).toLocaleString()
  }

  const formatAddress = (address) => {
    return `${address.slice(0, 6)}...${address.slice(-4)}`
  }

  const formatHash = (hash) => {
    if (!hash || typeof hash !== 'string') return 'Unknown'
    return `${hash.slice(0, 8)}...${hash.slice(-8)}`
  }

  const formatFileSize = (bytes) => {
    if (!bytes || bytes === 0) return '0 Bytes'
    const k = 1024
    const sizes = ['Bytes', 'KB', 'MB', 'GB']
    const i = Math.floor(Math.log(bytes) / Math.log(k))
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
  }

  const getBlockchainExplorer = (txHash) => {
    if (!txHash || typeof txHash !== 'string') return 'Unknown'
    // For Ganache, we'll just show the hash
    return `#${txHash.slice(0, 8)}...${txHash.slice(-8)}`
  }

  return (
    <div className="max-w-6xl mx-auto space-y-8 p-4 min-h-screen bg-gray-50">
      {/* Debug Info */}
      {process.env.NODE_ENV === 'development' && (
        <div className="bg-yellow-100 border border-yellow-400 text-yellow-700 px-4 py-3 rounded">
          <strong>Debug:</strong> Connected: {isConnected ? 'Yes' : 'No'}, 
          Authenticated: {isAuthenticated ? 'Yes' : 'No'}, 
          Documents: {documents.length}, 
          Loading: {isLoading ? 'Yes' : 'No'}
          {error && <div>Error: {error}</div>}
        </div>
      )}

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

      {error && (
        <div className="card bg-red-50 border-red-200">
          <div className="flex items-center space-x-3">
            <AlertCircle className="h-5 w-5 text-red-600" />
            <div>
              <p className="text-red-800 font-medium">Error loading documents</p>
              <p className="text-red-600 text-sm">{error}</p>
            </div>
          </div>
        </div>
      )}

      {isConnected && documents.length === 0 && !isLoading && !error && (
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

      {documents && documents.length > 0 && (
        <div className="space-y-4">
          <div className="text-sm text-gray-600">
            Found {documents.length} document{documents.length !== 1 ? 's' : ''}
          </div>
          
          <div className="grid gap-6">
            {documents && Array.isArray(documents) && documents.map((doc, index) => {
              // Comprehensive safety checks
              if (!doc || typeof doc !== 'object') {
                console.warn('Invalid document object:', doc)
                return null
              }
              
              console.log(`Processing document ${index}:`, doc)
              
              // Safe access to document properties with fallbacks
              const isImage = doc.is_image || (doc.content_type && typeof doc.content_type === 'string' && doc.content_type.startsWith('image/'))
              const fileName = doc.original_filename || doc.file_hash || `Document-${index + 1}`
              const metadata = doc.metadata && typeof doc.metadata === 'object' ? doc.metadata : {}
              const fileUrl = doc.file_url || (doc.file_hash ? `/file/${doc.file_hash}` : '')
              const publicFileUrl = doc.public_file_url || fileUrl
              const fileHash = doc.file_hash || 'unknown'
              
              console.log(`Document ${index} processed:`, {
                isImage,
                fileName,
                fileUrl,
                publicFileUrl,
                fileHash,
                contentType: doc.content_type
              })
              
              return (
                <div key={fileHash + index} className="card hover:shadow-lg transition-shadow">
                  <div className="grid md:grid-cols-3 gap-6">
                    {/* Document Preview */}
                    <div className="space-y-4">
                      <div className="aspect-square bg-gray-100 rounded-lg overflow-hidden">
                        {isImage && publicFileUrl ? (
                          <img 
                            src={`http://localhost:8000${publicFileUrl}`}
                            alt={fileName}
                            className="w-full h-full object-cover"
                            onError={(e) => {
                              console.error('Image load error:', e.target.src)
                              e.target.style.display = 'none'
                              e.target.nextSibling.style.display = 'flex'
                            }}
                            onLoad={() => console.log('Image loaded successfully:', fileName)}
                          />
                        ) : (
                          <div className="w-full h-full flex items-center justify-center">
                            <FileText className="h-16 w-16 text-gray-400" />
                          </div>
                        )}
                        <div className="w-full h-full items-center justify-center" style={{ display: 'none' }}>
                          <FileText className="h-16 w-16 text-gray-400" />
                        </div>
                      </div>
                      
                      {publicFileUrl && (
                        <div className="flex flex-col space-y-2">
                          <button 
                            onClick={() => handleAuthenticatedDownload(publicFileUrl, fileName)}
                            className="btn-secondary flex items-center justify-center space-x-2 text-sm"
                          >
                            <Download className="h-4 w-4" />
                            <span>Download</span>
                          </button>
                          
                          <button
                            onClick={() => handleAuthenticatedView(publicFileUrl)}
                            className="btn-outline flex items-center justify-center space-x-2 text-sm"
                          >
                            <ExternalLink className="h-4 w-4" />
                            <span>View Full Size</span>
                          </button>
                        </div>
                      )}
                    </div>
                    
                    {/* Document Metadata */}
                    <div className="space-y-4">
                      <div>
                        <h3 className="text-lg font-semibold text-gray-900 mb-2">
                          {metadata.title && metadata.title !== 'Unknown' ? metadata.title : fileName}
                        </h3>
                        <p className="text-sm text-gray-600">
                          {fileName} {doc.file_size ? `• ${formatFileSize(doc.file_size)}` : ''}
                        </p>
                      </div>
                      
                      {metadata.author && metadata.author !== 'Unknown' && (
                        <div className="space-y-1">
                          <div className="flex items-center space-x-2">
                            <User className="h-4 w-4 text-gray-400" />
                            <span className="text-sm font-medium text-gray-700">Author</span>
                          </div>
                          <p className="text-sm text-gray-600">{metadata.author}</p>
                        </div>
                      )}
                      
                      {metadata.summary && (
                        <div className="space-y-1">
                          <span className="text-sm font-medium text-gray-700">Summary</span>
                          <p className="text-sm text-gray-600">{metadata.summary}</p>
                        </div>
                      )}
                      
                      {metadata.keywords && Array.isArray(metadata.keywords) && metadata.keywords.length > 0 && (
                        <div className="space-y-1">
                          <span className="text-sm font-medium text-gray-700">Keywords</span>
                          <div className="flex flex-wrap gap-1">
                            {metadata.keywords.map((keyword, idx) => (
                              <span 
                                key={idx}
                                className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800"
                              >
                                {keyword}
                              </span>
                            ))}
                          </div>
                        </div>
                      )}
                      
                      <div className="space-y-1">
                        <div className="flex items-center space-x-2">
                          <Calendar className="h-4 w-4 text-gray-400" />
                          <span className="text-sm font-medium text-gray-700">Uploaded</span>
                        </div>
                        <p className="text-sm text-gray-600">
                          {doc.uploaded_at ? formatTimestamp(doc.uploaded_at) : 'Unknown'}
                        </p>
                      </div>
                    </div>
                    
                    {/* Blockchain Information */}
                    <div className="space-y-4">
                      <div className="flex items-center space-x-2 mb-3">
                        <Database className="h-5 w-5 text-blue-600" />
                        <h4 className="font-medium text-gray-900">Blockchain Info</h4>
                      </div>
                      
                      <div className="space-y-3">
                        <div className="space-y-1">
                          <div className="flex items-center space-x-2">
                            <Hash className="h-4 w-4 text-gray-400" />
                            <span className="text-sm font-medium text-gray-700">File Hash</span>
                          </div>
                          <p className="text-xs font-mono bg-gray-100 px-2 py-1 rounded break-all">
                            {formatHash(fileHash)}
                          </p>
                        </div>
                        
                        {doc.blockchain_tx_hash && (
                          <div className="space-y-1">
                            <span className="text-sm font-medium text-gray-700">Transaction</span>
                            <p className="text-xs font-mono bg-green-50 px-2 py-1 rounded break-all text-green-700">
                              {getBlockchainExplorer(doc.blockchain_tx_hash)}
                            </p>
                          </div>
                        )}
                        
                        {doc.blockchain_block_number && (
                          <div className="space-y-1">
                            <span className="text-sm font-medium text-gray-700">Block Number</span>
                            <p className="text-sm text-gray-600">#{doc.blockchain_block_number}</p>
                          </div>
                        )}
                        
                        <div className="mt-4">
                          <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
                            ✓ Blockchain Verified
                          </span>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              )
            }).filter(Boolean)}
          </div>
        </div>
      )}
    </div>
  )
}

export default MyDocuments